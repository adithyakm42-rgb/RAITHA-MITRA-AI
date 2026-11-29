import React from 'react';
import { Link } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { motion } from 'framer-motion';
import {
  ArrowRight,
  BarChart3,
  Building2,
  CheckCircle2,
  Compass,
  Database,
  ExternalLink,
  IndianRupee,
  LayoutDashboard,
  ShieldCheck,
  Sparkles,
  TrendingUp,
} from 'lucide-react';
import { useLanguage } from '../context/LanguageContext';
import { dataStatusService } from '../services/dataStatusService';
import { ThreeDHero } from '../components/hero/ThreeDHero';
import { DataFreshnessIndicator } from '../components/common/DataFreshnessIndicator';
import { formatObservationDate, formatTimestamp } from '../utils/formatters';

export const LandingPage: React.FC = () => {
  const { language, t } = useLanguage();

  const statusQuery = useQuery({
    queryKey: ['data-status'],
    queryFn: ({ signal }) => dataStatusService.getDataStatus(signal),
    retry: 1,
    staleTime: 60_000,
  });

  const sourcesQuery = useQuery({
    queryKey: ['data-sources'],
    queryFn: ({ signal }) => dataStatusService.getSources(signal),
    retry: 1,
    staleTime: 300_000,
  });

  const statusData = statusQuery.data?.data;
  const sourcesList = sourcesQuery.data?.data ?? [];

  const features = [
    {
      icon: IndianRupee,
      title: t('landing.feature_1_title'),
      desc: t('landing.feature_1_desc'),
    },
    {
      icon: TrendingUp,
      title: t('landing.feature_2_title'),
      desc: t('landing.feature_2_desc'),
    },
    {
      icon: Building2,
      title: t('landing.feature_3_title'),
      desc: t('landing.feature_3_desc'),
    },
    {
      icon: Sparkles,
      title: t('landing.feature_4_title'),
      desc: t('landing.feature_4_desc'),
    },
  ];

  const steps = [
    {
      icon: Compass,
      title: t('landing.step_1_title'),
      desc: t('landing.step_1_desc'),
    },
    {
      icon: BarChart3,
      title: t('landing.step_2_title'),
      desc: t('landing.step_2_desc'),
    },
    {
      icon: CheckCircle2,
      title: t('landing.step_3_title'),
      desc: t('landing.step_3_desc'),
    },
  ];

  return (
    <div className="space-y-14 pb-8">
      {/* Hero Section */}
      <section className="relative rounded-[2rem] bg-gradient-to-br from-forest-950 via-forest-900 to-emerald-800 text-white p-6 sm:p-10 lg:p-12 shadow-2xl border border-emerald-700/40 overflow-hidden">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-center">
          <motion.div
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.4 }}
            className="lg:col-span-7 space-y-6"
          >
            <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full glass-dark text-emerald-200 text-xs sm:text-sm font-bold">
              <ShieldCheck className="w-4 h-4 text-amber-300 flex-shrink-0" aria-hidden="true" />
              <span>{t('landing.hero_badge')}</span>
            </div>

            <h1 className="text-3xl sm:text-4xl lg:text-5xl font-black tracking-tight leading-[1.12] text-white">
              {t('landing.hero_title')}
            </h1>

            <p className="text-base sm:text-lg text-emerald-100/90 font-medium leading-relaxed max-w-2xl">
              {t('landing.hero_subtitle')}
            </p>

            <div className="flex flex-col sm:flex-row gap-3 pt-2">
              <Link
                to="/prices/today"
                className="inline-flex items-center justify-center gap-2.5 px-6 py-4 rounded-2xl bg-amber-400 hover:bg-amber-300 text-forest-950 font-black text-base shadow-lg transition-colors"
              >
                <span>{t('landing.cta_explore')}</span>
                <ArrowRight className="w-5 h-5" aria-hidden="true" />
              </Link>
              <Link
                to="/dashboard"
                className="inline-flex items-center justify-center gap-2.5 px-6 py-4 rounded-2xl bg-emerald-700/80 hover:bg-emerald-600 text-white font-bold text-base border border-emerald-400/40 shadow transition-colors"
              >
                <LayoutDashboard className="w-5 h-5 text-emerald-200" aria-hidden="true" />
                <span>{t('landing.cta_dashboard')}</span>
              </Link>
            </div>
          </motion.div>

          {/* Lazy-Loaded 3D Visual + Static Fallback */}
          <div className="lg:col-span-5">
            <ThreeDHero />
          </div>
        </div>
      </section>

      {/* Live API Platform Statistics (Only backed by /api/v1/data-status) */}
      <section aria-labelledby="live-stats-heading" className="space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 id="live-stats-heading" className="text-2xl sm:text-3xl font-black text-forest-950">
              {t('landing.live_stats_title')}
            </h2>
          </div>
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-emerald-100 text-emerald-900 text-xs font-bold">
            <Database className="w-3.5 h-3.5 text-emerald-700" aria-hidden="true" />
            <span>{t('landing.live_stats_badge')}</span>
          </span>
        </div>

        {statusQuery.isLoading ? (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4" role="status">
            {[1, 2, 3, 4].map((n) => (
              <div key={n} className="glass-panel rounded-3xl p-5 animate-pulse space-y-3">
                <div className="h-4 w-28 bg-emerald-200 rounded" />
                <div className="h-8 w-20 bg-emerald-100 rounded" />
              </div>
            ))}
            <span className="sr-only">{t('states.loading')}</span>
          </div>
        ) : statusQuery.isError || !statusData ? (
          <div className="glass-panel rounded-3xl p-5 border border-amber-200 bg-amber-50/60 text-sm font-semibold text-amber-950">
            {t('landing.stats_unavailable')}
          </div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <article className="glass-panel rounded-3xl p-5 shadow-farmer-card space-y-1.5">
              <p className="text-xs font-bold uppercase tracking-wider text-emerald-800">
                {t('landing.stats_records')}
              </p>
              <p className="text-3xl font-black text-forest-950">
                {statusData.total_records_ingested.toLocaleString('en-IN')}
              </p>
              <p className="text-xs text-slate-600 font-medium">
                {t('landing.stats_rejected')}: {statusData.total_records_rejected}
              </p>
            </article>

            <article className="glass-panel rounded-3xl p-5 shadow-farmer-card space-y-2">
              <p className="text-xs font-bold uppercase tracking-wider text-emerald-800">
                {t('landing.stats_freshness')}
              </p>
              <div>
                <DataFreshnessIndicator status={statusData.data_freshness} />
              </div>
            </article>

            <article className="glass-panel rounded-3xl p-5 shadow-farmer-card space-y-1.5">
              <p className="text-xs font-bold uppercase tracking-wider text-emerald-800">
                {t('landing.stats_latest_obs')}
              </p>
              <p className="text-xl font-black text-forest-950">
                {formatObservationDate(statusData.latest_observation_date, language)}
              </p>
            </article>

            <article className="glass-panel rounded-3xl p-5 shadow-farmer-card space-y-1.5">
              <p className="text-xs font-bold uppercase tracking-wider text-emerald-800">
                {t('landing.stats_last_sync')}
              </p>
              <p className="text-base font-extrabold text-forest-950">
                {formatTimestamp(statusData.last_sync_timestamp, language)}
              </p>
            </article>
          </div>
        )}
      </section>

      {/* Feature Cards */}
      <section aria-labelledby="features-heading" className="space-y-6">
        <div className="max-w-2xl">
          <h2 id="features-heading" className="text-2xl sm:text-3xl font-black text-forest-950">
            {t('landing.features_title')}
          </h2>
          <p className="mt-1.5 text-sm sm:text-base text-slate-600 font-medium">
            {t('landing.features_subtitle')}
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {features.map((feat) => {
            const Icon = feat.icon;
            return (
              <article
                key={feat.title}
                className="glass-panel rounded-3xl p-6 shadow-farmer-card hover:shadow-farmer-card-hover transition-shadow space-y-3"
              >
                <div className="w-12 h-12 rounded-2xl bg-gradient-to-br from-emerald-600 to-forest-900 text-white flex items-center justify-center shadow-sm">
                  <Icon className="w-6 h-6" aria-hidden="true" />
                </div>
                <h3 className="text-lg font-extrabold text-forest-950">{feat.title}</h3>
                <p className="text-sm text-slate-600 leading-relaxed">{feat.desc}</p>
              </article>
            );
          })}
        </div>
      </section>

      {/* How It Works */}
      <section aria-labelledby="how-heading" className="glass-panel rounded-[2rem] p-6 sm:p-8 shadow-farmer-card space-y-6">
        <h2 id="how-heading" className="text-2xl sm:text-3xl font-black text-forest-950">
          {t('landing.how_it_works_title')}
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {steps.map((step) => {
            const Icon = step.icon;
            return (
              <article
                key={step.title}
                className="bg-cream-50 rounded-2xl p-5 border border-emerald-200/70 space-y-2.5"
              >
                <div className="w-10 h-10 rounded-xl bg-emerald-100 text-emerald-800 flex items-center justify-center">
                  <Icon className="w-5 h-5" aria-hidden="true" />
                </div>
                <h3 className="text-base font-extrabold text-forest-950">{step.title}</h3>
                <p className="text-sm text-slate-600 leading-relaxed">{step.desc}</p>
              </article>
            );
          })}
        </div>
      </section>

      {/* Official Government Sources */}
      <section aria-labelledby="sources-heading" className="space-y-4">
        <div>
          <h2 id="sources-heading" className="text-2xl font-black text-forest-950">
            {t('landing.sources_title')}
          </h2>
          <p className="mt-1 text-sm text-slate-600 font-medium">
            {t('landing.sources_subtitle')}
          </p>
        </div>

        {sourcesQuery.isError ? (
          <div className="p-4 rounded-2xl bg-amber-50 border border-amber-200 text-sm text-amber-900 font-semibold">
            {t('landing.view_sources_error')}
          </div>
        ) : (
          <div className="grid grid-cols-1 gap-4">
            {sourcesList.map((src) => (
              <article
                key={src.catalog_id}
                className="glass-panel rounded-3xl p-6 shadow-farmer-card space-y-3 border border-emerald-200"
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <h3 className="text-lg font-extrabold text-forest-950">{src.name}</h3>
                  {!src.is_real_time && (
                    <span className="px-3 py-1 rounded-full bg-amber-100 text-amber-950 text-xs font-bold">
                      {t('landing.sources_non_realtime')}
                    </span>
                  )}
                </div>
                <p className="text-sm text-slate-700 leading-relaxed">{src.description}</p>
                <div className="flex flex-wrap items-center gap-4 text-xs text-slate-600 font-semibold">
                  <span>{src.publisher}</span>
                  <span>• {src.update_cadence}</span>
                  <a
                    href={src.endpoint_url}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center gap-1 text-emerald-800 hover:underline font-bold"
                  >
                    <span>Catalog ID: {src.catalog_id}</span>
                    <ExternalLink className="w-3.5 h-3.5" aria-hidden="true" />
                  </a>
                </div>
                <p className="text-xs text-slate-600 bg-cream-100 p-3 rounded-xl border border-emerald-200/60">
                  {src.disclaimer}
                </p>
              </article>
            ))}
          </div>
        )}
      </section>
    </div>
  );
};
