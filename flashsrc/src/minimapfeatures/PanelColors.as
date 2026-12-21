package minimapfeatures
{
   import flash.display.DisplayObjectContainer;
   import flash.events.TimerEvent;
   import flash.filters.ColorMatrixFilter;
   import flash.geom.ColorTransform;
   import flash.utils.Dictionary;
   import flash.utils.Timer;
   import flash.utils.getDefinitionByName;
   import net.wg.gui.battle.components.BattleUIDisplayable;

   // Zugfarben gegnerischer Zuege im Gefecht.
   //
   // Spielerliste: Python schickt vehicleID -> 0xRRGGBB (as_setColors). Getoent
   // werden nur die Hintergruende LEBENDER Spieler (bg, normAltBg). Die
   // Hintergruende Zerstoerter (deadBg, deadAltBg) bleiben unveraendert, tote
   // Spieler sehen also ganz normal aus.
   //
   // Minimap: Python stellt jedes Fahrzeug-Symbol per gotoAndStop auf ein Bild
   // (1 = normal, 2.. = Zugfarbe 1..). Dieses Modul liest currentFrame und
   // setzt auf die Beschriftungs-Textfelder einen Farbfilter (vor dem
   // vorhandenen Schatten, damit die Schrift lesbar bleibt). Zerstoerte
   // Fahrzeuge bleiben normal.
   //
   // Minimal-invasiv: Nichts wird ersetzt, verschoben oder hinzugefuegt.
   // Ein Timer (1 s) gleicht neu angelegte oder neu zugeordnete Zeilen und
   // Symbole ab; nicht mehr gewuenschte Faerbungen werden zurueckgesetzt.
   public class PanelColors extends BattleUIDisplayable
   {
      private static const ALIVE_BG_NAMES:Array = ["bg","normAltBg"];

      private static const DEAD_BG_NAMES:Array = ["deadBg","deadAltBg"];

      private static const LABEL_NAMES:Array = ["vehicleNameTextFieldClassic","vehicleNameTextFieldAlt"];

      private static const NORMAL:ColorTransform = new ColorTransform();

      private static const MAX_DEPTH:int = 5;

      public var battlePage:* = null;

      public var componentName:String = null;

      // wird von Python belegt (DAAPI)
      public var py_log:Function = null;

      private var _colors:Object = {};

      private var _strength:Number = 0.5;

      // Zeile (listItem) -> gesetzte Farbe
      private var _tinted:Dictionary = new Dictionary(true);

      private var _palette:Array = [];

      private var _minimapEnabled:Boolean = false;

      // Textfeld -> Original-Filter / gesetzte Farbe
      private var _labelOriginal:Dictionary = new Dictionary(true);

      private var _labelTinted:Dictionary = new Dictionary(true);

      private var _timer:Timer = null;

      private var _panelErrorLogged:Boolean = false;

      private var _minimapErrorLogged:Boolean = false;

      private var _lastPanelReport:String = null;

      private var _lastMinimapReport:String = null;

      public function PanelColors()
      {
         super();
      }

      public function initBattle() : void
      {
         if(!this.battlePage.contains(this))
         {
            this.battlePage.addChild(this);
         }
         if(!this.battlePage.isFlashComponentRegisteredS(this.componentName))
         {
            this.battlePage.registerFlashComponentS(this,this.componentName);
         }
      }

      public function finiBattle() : void
      {
         try
         {
            if(this.battlePage.isFlashComponentRegisteredS(this.componentName))
            {
               this.battlePage.unregisterFlashComponentS(this.componentName);
            }
            if(this.battlePage.contains(this))
            {
               this.battlePage.removeChild(this);
            }
         }
         catch(e:Error)
         {
         }
      }

      override protected function onPopulate() : void
      {
         super.onPopulate();
         this._timer = new Timer(1000);
         this._timer.addEventListener(TimerEvent.TIMER,this.onTimer);
         this._timer.start();
      }

      override protected function onDispose() : void
      {
         if(this._timer != null)
         {
            this._timer.stop();
            this._timer.removeEventListener(TimerEvent.TIMER,this.onTimer);
            this._timer = null;
         }
         this._colors = {};
         this._minimapEnabled = false;
         this.applyPanel();
         this.applyMinimap();
         this.finiBattle();
         this.battlePage = null;
         super.onDispose();
      }

      public function as_setColors(colors:Object, strength:Number) : void
      {
         this._colors = colors != null ? colors : {};
         this._strength = Math.max(0,Math.min(1,strength));
         this.applyPanel();
      }

      public function as_setMinimapPalette(palette:Array, enabled:Boolean) : void
      {
         this._palette = palette != null ? palette : [];
         this._minimapEnabled = enabled;
         this.applyMinimap();
      }

      public function as_refreshMinimap() : void
      {
         this.applyMinimap();
      }

      private function onTimer(event:TimerEvent) : void
      {
         this.applyPanel();
         this.applyMinimap();
      }

      // ---------------------------------------------------------------- Spielerliste

      private function applyPanel() : void
      {
         var wanted:Dictionary = new Dictionary(true);
         var total:int = 0;
         var found:int = 0;
         var key:String = null;
         var item:* = null;
         var color:uint = 0;
         try
         {
            for(key in this._colors)
            {
               total++;
               item = this.getListItem(Number(key));
               if(item != null)
               {
                  found++;
                  wanted[item] = uint(this._colors[key]);
               }
            }
            for(item in this._tinted)
            {
               if(!(item in wanted))
               {
                  this.tintRow(item,NORMAL);
                  delete this._tinted[item];
               }
            }
            for(item in wanted)
            {
               color = wanted[item];
               if(!(item in this._tinted) || this._tinted[item] != color)
               {
                  this.tintRow(item,this.makeTransform(color));
                  this._tinted[item] = color;
               }
            }
            this.reportPanel(total,found);
         }
         catch(e:Error)
         {
            if(!this._panelErrorLogged)
            {
               this._panelErrorLogged = true;
               this.log("Fehler Spielerliste: " + e.name + " / " + e.message);
            }
         }
      }

      private function getListItem(vehicleID:Number) : *
      {
         if(this.battlePage == null || !this.battlePage.hasOwnProperty("playersPanel"))
         {
            return null;
         }
         var panel:* = this.battlePage.playersPanel;
         if(panel == null)
         {
            return null;
         }
         var holder:* = panel.listRight.getHolderByVehicleID(vehicleID);
         if(!holder)
         {
            holder = panel.listLeft.getHolderByVehicleID(vehicleID);
         }
         if(!holder)
         {
            return null;
         }
         return holder.getListItem();
      }

      private function makeTransform(color:uint) : ColorTransform
      {
         var keep:Number = 1 - this._strength;
         return new ColorTransform(keep,keep,keep,1,(color >> 16 & 0xFF) * this._strength,(color >> 8 & 0xFF) * this._strength,(color & 0xFF) * this._strength,0);
      }

      private function tintRow(item:*, transform:ColorTransform) : void
      {
         setTransform(item,ALIVE_BG_NAMES,transform);
         // Tote immer normal (auch falls eine aeltere Version sie getoent hat)
         setTransform(item,DEAD_BG_NAMES,NORMAL);
      }

      private static function setTransform(item:*, names:Array, transform:ColorTransform) : void
      {
         var name:String = null;
         for each(name in names)
         {
            if(item.hasOwnProperty(name) && item[name] != null)
            {
               item[name].transform.colorTransform = transform;
            }
         }
      }

      private function reportPanel(total:int, found:int) : void
      {
         var text:String = "Spielerliste: " + found + " von " + total + " Zeilen gefaerbt";
         if(text != this._lastPanelReport)
         {
            this._lastPanelReport = text;
            this.log(text);
         }
      }

      // ---------------------------------------------------------------- Minimap

      private function applyMinimap() : void
      {
         var entries:Array = [];
         var wanted:Dictionary = new Dictionary(true);
         var entry:* = null;
         var index:int = 0;
         var colored:int = 0;
         var tf:* = null;
         var name:String = null;
         try
         {
            if(this._minimapEnabled && this.battlePage != null && this.battlePage.hasOwnProperty("minimap") && this.battlePage.minimap != null)
            {
               collectEntries(this.battlePage.minimap,entries,0);
            }
            for each(entry in entries)
            {
               index = int(entry.currentFrame) - 2;
               if(index < 0 || index >= this._palette.length || isDead(entry))
               {
                  continue;
               }
               colored++;
               for each(name in LABEL_NAMES)
               {
                  tf = entry[name];
                  if(tf != null)
                  {
                     wanted[tf] = uint(this._palette[index]);
                  }
               }
            }
            for(tf in this._labelTinted)
            {
               if(!(tf in wanted))
               {
                  tf.filters = this._labelOriginal[tf];
                  delete this._labelTinted[tf];
               }
            }
            for(tf in wanted)
            {
               if(!(tf in this._labelTinted) || this._labelTinted[tf] != wanted[tf])
               {
                  if(!(tf in this._labelOriginal))
                  {
                     this._labelOriginal[tf] = tf.filters;
                  }
                  tf.filters = [solidColorFilter(wanted[tf])].concat(this._labelOriginal[tf]);
                  this._labelTinted[tf] = wanted[tf];
               }
            }
            this.reportMinimap(entries.length,colored);
         }
         catch(e:Error)
         {
            if(!this._minimapErrorLogged)
            {
               this._minimapErrorLogged = true;
               this.log("Fehler Minimap: " + e.name + " / " + e.message);
            }
         }
      }

      private static function collectEntries(container:*, result:Array, depth:int) : void
      {
         var i:int = 0;
         var child:* = null;
         if(depth > MAX_DEPTH || !(container is DisplayObjectContainer))
         {
            return;
         }
         i = 0;
         while(i < container.numChildren)
         {
            child = container.getChildAt(i);
            if(child != null)
            {
               if(child.hasOwnProperty("vehicleNameTextFieldClassic") && child.hasOwnProperty("currentFrame"))
               {
                  result.push(child);
               }
               else
               {
                  collectEntries(child,result,depth + 1);
               }
            }
            i++;
         }
      }

      private static function isDead(entry:*) : Boolean
      {
         return entry.hasOwnProperty("deadAnimation") && entry.deadAnimation != null && entry.deadAnimation.visible || entry.hasOwnProperty("deadPermanentAnimation") && entry.deadPermanentAnimation != null && entry.deadPermanentAnimation.visible;
      }

      private static function solidColorFilter(color:uint) : ColorMatrixFilter
      {
         return new ColorMatrixFilter([0,0,0,0,color >> 16 & 0xFF,0,0,0,0,color >> 8 & 0xFF,0,0,0,0,color & 0xFF,0,0,0,1,0]);
      }

      private function reportMinimap(total:int, colored:int) : void
      {
         // nur bei Aenderung der gefaerbten Anzahl (die Gesamtzahl schwankt mit dem Aufklaeren)
         var text:String = "Minimap: " + colored + " Fahrzeug-Symbole gefaerbt";
         if(text != this._lastMinimapReport)
         {
            this._lastMinimapReport = text;
            this.log(text + " (" + total + " Fahrzeug-Symbole auf der Minimap)");
         }
      }

      private function log(message:String) : void
      {
         try
         {
            if(this.py_log != null)
            {
               this.py_log(message);
            }
            else
            {
               getDefinitionByName("DebugUtils").LOG_ERROR("MinimapFeatures PanelColors: " + message);
            }
         }
         catch(e:Error)
         {
         }
      }
   }
}
