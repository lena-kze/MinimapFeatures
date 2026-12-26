package
{
   import flash.utils.getDefinitionByName;
   import minimapfeatures.PanelColors;
   import minimapfeatures.SquadKillLog;
   import net.wg.infrastructure.base.AbstractView;

   // Wird von Python als unsichtbares Fenster im Gefecht geladen. Haengt die
   // Komponenten PanelColors und SquadKillLog an die Gefechtsseite und meldet sie bei Python an
   // (gleiches Muster wie "OldSkool Players Panel API"). Danach nimmt es sich
   // selbst aus dem Fenster-Container.
   public dynamic class MinimapFeaturesInjector extends AbstractView
   {
      public static const COMPONENT_NAME:String = "MinimapFeaturesPanelColorsUI";

      public static const KILL_LOG_NAME:String = "MinimapFeaturesSquadKillLogUI";

      public function MinimapFeaturesInjector()
      {
         super();
      }

      override protected function onPopulate() : void
      {
         super.onPopulate();
         var views:* = null;
         var windows:* = null;
         try
         {
            var app:* = getDefinitionByName("App");
            var layers:* = getDefinitionByName("net.wg.data.constants.generated.LAYER_NAMES");
            var pageClass:Class = getDefinitionByName("net.wg.gui.battle.views.BaseBattlePage") as Class;
            views = app.containerMgr.getContainer(layers.LAYER_ORDER.indexOf(layers.VIEWS));
            windows = app.containerMgr.getContainer(layers.LAYER_ORDER.indexOf(layers.WINDOWS));
            var i:int = 0;
            while(i < views.numChildren)
            {
               var view:* = views.getChildAt(i);
               if(view is pageClass)
               {
                  if(!view.isFlashComponentRegisteredS(COMPONENT_NAME))
                  {
                     var colors:PanelColors = new PanelColors();
                     colors.componentName = COMPONENT_NAME;
                     colors.battlePage = view;
                     colors.initBattle();
                  }
                  if(!view.isFlashComponentRegisteredS(KILL_LOG_NAME))
                  {
                     var kills:SquadKillLog = new SquadKillLog();
                     kills.componentName = KILL_LOG_NAME;
                     kills.battlePage = view;
                     kills.initBattle();
                  }
                  break;
               }
               i++;
            }
         }
         catch(e:Error)
         {
            logError("MinimapFeaturesInjector: " + e.name + " / " + e.message);
         }
         try
         {
            if(views != null)
            {
               views.setFocusedView(views.getTopmostView());
            }
            if(windows != null && windows.contains(this))
            {
               windows.removeChild(this);
            }
         }
         catch(e2:Error)
         {
            logError("MinimapFeaturesInjector (Aufraeumen): " + e2.name + " / " + e2.message);
         }
      }

      internal static function logError(message:String) : void
      {
         try
         {
            getDefinitionByName("DebugUtils").LOG_ERROR(message);
         }
         catch(e:Error)
         {
         }
      }
   }
}
