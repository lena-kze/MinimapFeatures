package minimapfeatures
{
   import flash.events.TimerEvent;
   import flash.geom.ColorTransform;
   import flash.utils.Dictionary;
   import flash.utils.Timer;
   import flash.utils.getDefinitionByName;
   import net.wg.gui.battle.components.BattleUIDisplayable;

   // Zugfarben gegnerischer Zuege in der Spielerliste.
   //
   // Python schickt vehicleID -> 0xRRGGBB (as_setColors). Getoent
   // werden nur die Hintergruende LEBENDER Spieler (bg, normAltBg). Die
   // Hintergruende Zerstoerter (deadBg, deadAltBg) bleiben unveraendert, tote
   // Spieler sehen also ganz normal aus.
   //
   // Minimal-invasiv: Nichts wird ersetzt, verschoben oder hinzugefuegt.
   // Ein Timer (1 s) gleicht neu angelegte oder neu zugeordnete Zeilen ab; nicht mehr gewuenschte Faerbungen werden zurueckgesetzt.
   public class PanelColors extends BattleUIDisplayable
   {
      private static const ALIVE_BG_NAMES:Array = ["bg","normAltBg"];

      private static const DEAD_BG_NAMES:Array = ["deadBg","deadAltBg"];

      private static const NORMAL:ColorTransform = new ColorTransform();

      public var battlePage:* = null;

      public var componentName:String = null;

      // wird von Python belegt (DAAPI)
      public var py_log:Function = null;

      private var _colors:Object = {};

      private var _strength:Number = 0.5;

      // Zeile (listItem) -> gesetzte Farbe
      private var _tinted:Dictionary = new Dictionary(true);

      private var _timer:Timer = null;

      private var _panelErrorLogged:Boolean = false;

      private var _lastPanelReport:String = null;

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
         this.applyPanel();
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

      private function onTimer(event:TimerEvent) : void
      {
         this.applyPanel();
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
