package minimapfeatures
{
   import flash.display.DisplayObjectContainer;
   import flash.events.TimerEvent;
   import flash.utils.Timer;
   import flash.utils.getDefinitionByName;
   import net.wg.gui.battle.components.BattleUIDisplayable;

   // Gefilterter Toetungslog: nur die Kills der eigenen Zugmitglieder.
   //
   // Das Spiel kann seinen Log nur ganz zeigen oder verstecken. Deshalb gibt
   // es hier eine zweite Liste aus derselben Spielklasse (MessageListDAAPI) im
   // selben Container an derselben Stelle. Python schickt Einstellungen und
   // Texte des Spiels weiter, Aussehen und Anzeigedauer sind damit gleich.
   // Python schaltet mit as_setShown um: entweder diese Liste oder das Original.
   public class SquadKillLog extends BattleUIDisplayable
   {
      private static const LIST_CLASS:String = "net.wg.gui.battle.views.messages.MessageListDAAPI";

      private static const CONTAINER_NAME:String = "messageListsContainer";

      // wie BaseBattlePage.PLAYER_MESSAGES_LIST_OFFSET
      private static const OFFSET_X:int = 350;

      private static const OFFSET_Y:int = -38;

      public var battlePage:* = null;

      public var componentName:String = null;

      // wird von Python belegt (DAAPI)
      public var py_log:Function = null;

      private var _list:* = null;

      private var _shown:Boolean = false;

      private var _timer:Timer = null;

      private var _errorLogged:Boolean = false;

      public function SquadKillLog()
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

      override protected function onDispose() : void
      {
         if(this._timer != null)
         {
            this._timer.stop();
            this._timer.removeEventListener(TimerEvent.TIMER,this.onTimer);
            this._timer = null;
         }
         try
         {
            if(this._list != null)
            {
               this._list.dispose();
            }
         }
         catch(e:Error)
         {
         }
         this._list = null;
         this.finiBattle();
         this.battlePage = null;
         super.onDispose();
      }

      public function as_setup(settings:Object) : void
      {
         if(this._list != null)
         {
            return;
         }
         try
         {
            var container:DisplayObjectContainer = this.battlePage.getChildByName(CONTAINER_NAME) as DisplayObjectContainer;
            if(container == null)
            {
               this.log("Meldungsbereich des Spiels nicht gefunden");
               return;
            }
            var listClass:Class = getDefinitionByName(LIST_CLASS) as Class;
            var list:* = new listClass(container);
            list.as_setupList(settings);
            list.visible = this._shown;
            this._list = list;
            this.updatePosition();
            // Minimap-Groesse und Aufloesung koennen sich jederzeit aendern
            this._timer = new Timer(250);
            this._timer.addEventListener(TimerEvent.TIMER,this.onTimer);
            this._timer.start();
            this.log("Liste fuer Zug-Kills bereit");
         }
         catch(e:Error)
         {
            this.logError(e);
         }
      }

      public function as_showKill(methodName:String, key:String, text:String) : void
      {
         if(this._list == null)
         {
            return;
         }
         try
         {
            this.updatePosition();
            this._list[methodName](key,text);
         }
         catch(e:Error)
         {
            this.logError(e);
         }
      }

      public function as_setShown(shown:Boolean) : void
      {
         this._shown = shown;
         if(this._list != null)
         {
            this._list.visible = shown;
         }
      }

      private function onTimer(event:TimerEvent) : void
      {
         try
         {
            this.updatePosition();
         }
         catch(e:Error)
         {
            this.logError(e);
         }
      }

      private function updatePosition() : void
      {
         if(this.battlePage == null || this.battlePage.minimap == null)
         {
            return;
         }
         var app:* = getDefinitionByName("App");
         var newX:Number = app.appWidth - OFFSET_X | 0;
         var newY:Number = app.appHeight - this.battlePage.minimap.getMessageCoordinate() + OFFSET_Y;
         if(this._list.x != newX || this._list.y != newY)
         {
            this._list.setLocation(newX,newY);
         }
      }

      private function logError(e:Error) : void
      {
         if(!this._errorLogged)
         {
            this._errorLogged = true;
            this.log("Fehler: " + e.name + " / " + e.message);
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
               getDefinitionByName("DebugUtils").LOG_ERROR("MinimapFeatures SquadKillLog: " + message);
            }
         }
         catch(e:Error)
         {
         }
      }
   }
}
