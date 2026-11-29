import React, { Suspense, useEffect } from 'react';
import { BrowserRouter, Navigate, Route, Routes, useLocation } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { MotionConfig } from 'framer-motion';
import { LanguageProvider, useLanguage } from './context/LanguageContext';
import { Navbar } from './components/common/Navbar';
import { Footer } from './components/common/Footer';
import { LoadingSkeleton } from './components/common/LoadingSkeleton';

// Lazy-loaded Route Pages for optimal mobile bundle size & code splitting
const LandingPage = React.lazy(() =>
  import('./pages/LandingPage').then((m) => ({ default: m.LandingPage }))
);
const FarmerDashboard = React.lazy(() =>
  import('./pages/FarmerDashboard').then((m) => ({ default: m.FarmerDashboard }))
);
const TodayPricesPage = React.lazy(() =>
  import('./pages/TodayPricesPage').then((m) => ({ default: m.TodayPricesPage }))
);
const HistoryPage = React.lazy(() =>
  import('./pages/HistoryPage').then((m) => ({ default: m.HistoryPage }))
);
const PredictionPage = React.lazy(() =>
  import('./pages/PredictionPage').then((m) => ({ default: m.PredictionPage }))
);
const ComparisonPage = React.lazy(() =>
  import('./pages/ComparisonPage').then((m) => ({ default: m.ComparisonPage }))
);
const InsightsPage = React.lazy(() =>
  import('./pages/InsightsPage').then((m) => ({ default: m.InsightsPage }))
);
const SmartMandiPage = React.lazy(() =>
  import('./pages/SmartMandiPage').then((m) => ({ default: m.SmartMandiPage }))
);

const createQueryClient = () =>
  new QueryClient({
    defaultOptions: {
      queries: {
        retry: 1,
        refetchOnWindowFocus: false,
        staleTime: 60_000,
      },
    },
  });

const DocumentTitleUpdater: React.FC = () => {
  const { pathname } = useLocation();
  const { t } = useLanguage();

  useEffect(() => {
    const titleMap: Record<string, string> = {
      '/': t('nav.home'),
      '/dashboard': t('nav.dashboard'),
      '/prices/today': t('nav.today_prices'),
      '/prices/history': t('nav.history'),
      '/compare': t('nav.compare'),
      '/smart-mandi': 'Smart Mandi Recommendation',
      '/predictions': t('nav.predictions'),
      '/insights': t('nav.insights'),
    };

    const pageTopic = titleMap[pathname] || t('app.name');
    document.title = `${pageTopic} | ${t('app.name')}`;
  }, [pathname, t]);

  return null;
};

export const AppShell: React.FC = () => {
  return (
    <div className="min-h-screen flex flex-col bg-cream-50 text-slate-900">
      <DocumentTitleUpdater />
      <Navbar />
      <main
        id="main-content"
        tabIndex={-1}
        className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 pt-6 focus:outline-none"
      >
        <Suspense fallback={<LoadingSkeleton count={3} variant="card" />}>
          <Routes>
            <Route path="/" element={<LandingPage />} />
            <Route path="/dashboard" element={<FarmerDashboard />} />
            <Route path="/prices/today" element={<TodayPricesPage />} />
            <Route path="/prices/history" element={<HistoryPage />} />
            <Route path="/compare" element={<ComparisonPage />} />
            <Route path="/smart-mandi" element={<SmartMandiPage />} />
            <Route path="/predictions" element={<PredictionPage />} />
            <Route path="/insights" element={<InsightsPage />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </Suspense>
      </main>
      <Footer />
    </div>
  );
};

interface AppProvidersProps {
  children: React.ReactNode;
  client?: QueryClient;
}

export const AppProviders: React.FC<AppProvidersProps> = ({ children, client }) => {
  const queryClient = React.useMemo(() => client ?? createQueryClient(), [client]);

  return (
    <QueryClientProvider client={queryClient}>
      <MotionConfig reducedMotion="user">
        <LanguageProvider>{children}</LanguageProvider>
      </MotionConfig>
    </QueryClientProvider>
  );
};

export const App: React.FC = () => {
  return (
    <AppProviders>
      <BrowserRouter>
        <AppShell />
      </BrowserRouter>
    </AppProviders>
  );
};

export default App;