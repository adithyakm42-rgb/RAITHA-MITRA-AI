import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import {
  Sprout,
  Phone,
  Home,
  LayoutDashboard,
  IndianRupee,
  TrendingUp,
  Scale,
  Sparkles,
  Lightbulb,
  Truck,
} from 'lucide-react';
import { useLanguage } from '../../context/LanguageContext';
import { LanguageSwitcher } from './LanguageSwitcher';

export const Navbar: React.FC = () => {
  const { t } = useLanguage();
  const location = useLocation();

  const navItems = [
    { to: '/', label: t('nav.home'), icon: Home },
    { to: '/dashboard', label: t('nav.dashboard'), icon: LayoutDashboard },
    { to: '/prices/today', label: t('nav.today_prices'), icon: IndianRupee },
    { to: '/prices/history', label: t('nav.history'), icon: TrendingUp },
    { to: '/compare', label: t('nav.compare'), icon: Scale },
    { to: '/smart-mandi', label: 'Smart Mandi', icon: Truck },
    { to: '/predictions', label: t('nav.predictions'), icon: Sparkles },
    { to: '/insights', label: t('nav.insights'), icon: Lightbulb },
  ];

  const mobileNavItems = [
    navItems[0],
    navItems[1],
    navItems[2],
    navItems[4],
    navItems[5],
  ];

  const isActive = (path: string) =>
    path === '/' ? location.pathname === '/' : location.pathname.startsWith(path);

  return (
    <>
      <a href="#main-content" className="skip-link visually-hidden">
        {t('nav.skip_to_content', 'Skip to main content')}
      </a>

      <header className="sticky top-0 z-50 bg-forest-900/95 backdrop-blur-md text-white shadow-lg border-b border-emerald-800/60 safe-top">
        <div className="h-1 bg-gradient-to-r from-amber-400 via-emerald-400 to-amber-500 w-full" />

        <div className="max-w-7xl mx-auto px-3 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16 sm:h-20 gap-2">
            <Link
              to="/"
              className="flex items-center gap-2.5 sm:gap-3 group focus-visible:outline-2 focus-visible:outline-amber-400 rounded-xl p-1"
            >
              <div className="w-10 h-10 sm:w-11 sm:h-11 rounded-xl bg-gradient-to-br from-emerald-400 to-emerald-700 flex items-center justify-center shadow-md border border-emerald-300/30 group-hover:scale-105 transition-transform">
                <Sprout className="w-6 h-6 text-white" aria-hidden="true" />
              </div>

              <div>
                <div className="flex items-center gap-2">
                  <span className="font-extrabold text-base sm:text-xl tracking-tight text-white">
                    {t('app.name')}
                  </span>
                </div>
                <p className="text-[11px] text-emerald-200/90 font-medium hidden sm:block">
                  {t('app.tagline')}
                </p>
              </div>
            </Link>

            <nav className="hidden lg:flex items-center gap-1" aria-label="Primary">
              {navItems.map((item) => {
                const Icon = item.icon;
                const active = isActive(item.to);

                return (
                  <Link
                    key={item.to}
                    to={item.to}
                    aria-current={active ? 'page' : undefined}
                    className={`px-3 py-2 rounded-xl text-sm font-semibold transition-all flex items-center gap-1.5 border ${
                      active
                        ? 'bg-emerald-700/90 text-white border-amber-400/70 shadow-sm underline decoration-amber-400 decoration-2 underline-offset-4'
                        : 'text-emerald-100/90 border-transparent hover:bg-emerald-800/60 hover:text-white'
                    }`}
                  >
                    <Icon className="w-4 h-4 flex-shrink-0" aria-hidden="true" />
                    <span>{item.label}</span>
                  </Link>
                );
              })}
            </nav>

            <div className="flex items-center gap-2 sm:gap-3">
              <LanguageSwitcher />
              <a
                href="tel:18001801551"
                aria-label={`${t('nav.helpline')} 1800-180-1551`}
                className="inline-flex items-center gap-1.5 px-3 py-2 bg-amber-400 hover:bg-amber-300 text-forest-950 text-xs sm:text-sm font-extrabold rounded-xl shadow transition-colors"
              >
                <Phone className="w-4 h-4" aria-hidden="true" />
                <span className="hidden xl:inline">1800-180-1551</span>
              </a>
            </div>
          </div>
        </div>
      </header>

      {/* Mobile Bottom Navigation Bar */}
      <nav
        aria-label="Mobile Bottom Navigation"
        className="lg:hidden fixed bottom-0 inset-x-0 z-50 bg-forest-900/95 backdrop-blur-md border-t border-emerald-700/60 safe-bottom shadow-2xl"
      >
        <div className="grid grid-cols-5 gap-1 px-1 py-1.5">
          {mobileNavItems.map((item) => {
            const Icon = item.icon;
            const active = isActive(item.to);

            return (
              <Link
                key={item.to}
                to={item.to}
                aria-current={active ? 'page' : undefined}
                className={`flex flex-col items-center justify-center py-1.5 px-1 rounded-xl text-[10px] sm:text-xs font-bold transition-colors text-center ${
                  active
                    ? 'bg-emerald-700 text-amber-300 border border-amber-400/50'
                    : 'text-emerald-100/80 hover:text-white'
                }`}
              >
                <Icon className="w-5 h-5 mb-0.5" aria-hidden="true" />
                <span className="truncate max-w-full">{item.label}</span>
              </Link>
            );
          })}
        </div>
      </nav>
    </>
  );
};