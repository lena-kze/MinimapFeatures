package minimapfeatures
{
   import flash.events.TimerEvent;
   import flash.geom.ColorTransform;
   import flash.utils.Dictionary;
   import flash.utils.Timer;
   import flash.utils.getDefinitionByName;
   import net.wg.gui.battle.components.BattleUIDisplayable;

   // Faerbt in der Spielerliste (Players Panel) den Zeilen-Hintergrund der
   // Spieler gegnerischer Zuege in der Zugfarbe ein.
   //
   // Minimal-invasiv: Es wird nichts ersetzt, verschoben oder hinzugefuegt.
   // Nur die vorhandenen Hintergrund-Grafiken der Zeile (bg, normAltBg, deadBg,
   // deadAltBg) bekommen eine Farbtransformation. Textfelder anderer Mods
   // (z. B. OldSkool Players Panel API) bleiben unberuehrt.
   //
   // Python schickt die Farben (vehicleID -> 0xRRGGBB) ueber as_setColors.
   // Ein Timer (1 s) wendet sie erneut an, damit auch spaeter angelegte oder
   // neu zugeordnete Zeilen stimmen. Zeilen, die keine Farbe mehr haben
   // sollen, werden auf das Original zurueckgesetzt.
   public class PanelColors extends BattleUIDisplayable
   {
      private static const BG_NAMES:Array = ["bg","normAltBg","deadBg","deadAltBg"];

      private static const NORMAL:ColorTransform = new ColorTransform();

      public var battlePage:* = null;

      public var componentName:String = null;

      // wird von Python belegt (DAAPI)
      public var py_log:Function = null;

      private var _colors:Object = {};

      private var _strength:Number = 0.5;

      // Zeile (listItem) -> Farbe, die gerade gesetzt ist
      private var _tinted:Dictionary = new Dictionary(true);

      private var _timer:Timer = null;

      private var _errorLogged:Boolean = false;

      private var _lastReport:String = null;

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
         this.applyAll();
         this.finiBattle();
         this.battlePage = null;
         super.onDispose();
      }

      public function as_setColors(colors:Object, strength:Number) : void
      {
         this._colors = colors != null ? colors : {};
         this._strength = Math.max(0,Math.min(1,strength));
         this.applyAll();
      }

      private function onTimer(event:TimerEvent) : void
      {
         this.applyAll();
      }

      private function applyAll() : void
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
            // Zeilen, die nicht mehr gefaerbt sein sollen: zurueck auf Original
            for(item in this._tinted)
            {
               if(!(item in wanted))
               {
                  this.tint(item,NORMAL);
                  delete this._tinted[item];
               }
            }
            for(item in wanted)
            {
               color = wanted[item];
               if(!(item in this._tinted) || this._tinted[item] != color)
               {
                  this.tint(item,this.makeTransform(color));
                  this._tinted[item] = color;
               }
            }
            this.report(total,found);
         }
         catch(e:Error)
         {
            if(!this._errorLogged)
            {
               this._errorLogged = true;
               this.log("Fehler beim Faerben: " + e.name + " / " + e.message);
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

      private function tint(item:*, transform:ColorTransform) : void
      {
         var name:String = null;
         var sprite:* = null;
         for each(name in BG_NAMES)
         {
            if(item.hasOwnProperty(name))
            {
               sprite = item[name];
               if(sprite != null)
               {
                  sprite.transform.colorTransform = transform;
               }
            }
         }
      }

      private function report(total:int, found:int) : void
      {
         var text:String = found + " von " + total + " Zeilen gefaerbt";
         if(text != this._lastReport)
         {
            this._lastReport = text;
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
