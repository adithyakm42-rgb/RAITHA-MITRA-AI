import React, { Suspense, useEffect, useState } from 'react';
import { Pause, Play, Sparkles } from 'lucide-react';
import heroFallbackImg from '../../assets/hero.png';
import { useLanguage } from '../../context/LanguageContext';

const LazyThreeDSceneCanvas = React.lazy(() => import('./ThreeDSceneCanvas'));

function detectWebGLSupport(): boolean {
  if (typeof window === 'undefined' || typeof document === 'undefined') {
    return false;
  }
  try {
    // Skip WebGL initialization in headless DOM test environments like jsdom
    if (typeof navigator !== 'undefined' && /jsdom/i.test(navigator.userAgent)) {
      return false;
    }
    const canvas = document.createElement('canvas');
    return Boolean(
      window.WebGLRenderingContext &&
        (canvas.getContext('webgl2') || canvas.getContext('webgl') || canvas.getContext('experimental-webgl'))
    );
  } catch {
    return false;
  }
}

export const ThreeDHero: React.FC = () => {
  const { t } = useLanguage();
  const [prefersReducedMotion, setPrefersReducedMotion] = useState<boolean>(false);
  const [userPaused, setUserPaused] = useState<boolean>(false);
  const [webglReady, setWebglReady] = useState<boolean>(false);

  useEffect(() => {
    setWebglReady(detectWebGLSupport());
    if (typeof window !== 'undefined' && typeof window.matchMedia === 'function') {
      const media = window.matchMedia('(prefers-reduced-motion: reduce)');
      setPrefersReducedMotion(media.matches);
      const listener = (e: MediaQueryListEvent) => setPrefersReducedMotion(e.matches);
      media.addEventListener?.('change', listener);
      return () => media.removeEventListener?.('change', listener);
    }
  }, []);

  const showInteractive3D = webglReady && !prefersReducedMotion && !userPaused;

  const fallbackImage = (
    <img
      src={heroFallbackImg}
      alt={t('hero.visual_alt')}
      width={640}
      height={440}
      fetchPriority="high"
      loading="eager"
      className="w-full h-full object-cover rounded-3xl"
    />
  );

  return (
    <div className="relative rounded-3xl overflow-hidden bg-gradient-to-br from-emerald-900 via-forest-900 to-emerald-950 border border-emerald-400/25 shadow-2xl aspect-[16/11] max-h-[420px] w-full">
      {/* Background/Fallback LCP image present so Hero paints cleanly even before WebGL hydrates */}
      <div className={`absolute inset-0 transition-opacity duration-300 ${showInteractive3D ? 'opacity-25' : 'opacity-100'}`}>
        {fallbackImage}
      </div>

      {/* Lazy-loaded React Three Fiber Scene */}
      {showInteractive3D && (
        <div className="relative z-10 w-full h-full">
          <Suspense fallback={fallbackImage}>
            <LazyThreeDSceneCanvas paused={userPaused} />
          </Suspense>
        </div>
      )}

      {/* Top Badge & WCAG 2.2.2 Pause/Play Control */}
      <div className="absolute top-3 inset-x-3 z-20 flex items-center justify-between gap-2">
        <span className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full glass-dark text-emerald-100 text-xs font-bold">
          <Sparkles className="w-3.5 h-3.5 text-amber-300" aria-hidden="true" />
          <span>{t('hero.badge_3d')}</span>
        </span>

        {webglReady && !prefersReducedMotion && (
          <button
            type="button"
            onClick={() => setUserPaused((p) => !p)}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-forest-950/90 hover:bg-forest-900 text-white text-xs font-bold border border-emerald-400/40 shadow transition-colors"
          >
            {userPaused ? (
              <>
                <Play className="w-3.5 h-3.5 text-emerald-300" aria-hidden="true" />
                <span>{t('hero.toggle_play')}</span>
              </>
            ) : (
              <>
                <Pause className="w-3.5 h-3.5 text-amber-300" aria-hidden="true" />
                <span>{t('hero.toggle_pause')}</span>
              </>
            )}
          </button>
        )}
      </div>

      {(!webglReady || prefersReducedMotion || userPaused) && (
        <div className="absolute bottom-3 inset-x-3 z-20">
          <p className="inline-block px-3 py-1 rounded-xl bg-forest-950/85 text-emerald-100 text-[11px] font-semibold border border-emerald-500/30">
            {t('hero.static_notice')}
          </p>
        </div>
      )}
    </div>
  );
};
