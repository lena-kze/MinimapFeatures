package net.wg.infrastructure.base
{
   import flash.display.MovieClip;

   // NUR zum Kompilieren (externe Bibliothek, landet nicht im SWF).
   // Zur Laufzeit wird die echte Klasse aus dem Spiel verwendet.
   public class AbstractView extends MovieClip
   {
      public function AbstractView()
      {
         super();
      }

      protected function onPopulate() : void
      {
      }

      protected function onDispose() : void
      {
      }
   }
}
