import React, { useState, useEffect } from 'react';
import {
  Sparkles, Layers, MessageSquare, AlertTriangle,
  Lightbulb, CheckCircle2, TrendingUp, Filter, RefreshCw
} from 'lucide-react';
import { mlAPI, analyticsAPI } from '../services/api';
import {
  SentimentBadge, PriorityBadge, CategoryBadge, EmotionBadge
} from '../components/StatusBadge';
import { useToast } from '../context/ToastContext';

export const AIInsights = () => {
  const toast = useToast();
  const [insightsData, setInsightsData] = useState(null);
  const [loading, setLoading] = useState(true);

  const fetchInsights = async () => {
    try {
      setLoading(true);
      const res = await mlAPI.getInsights();
      setInsightsData(res.data);
    } catch (err) {
      console.error('Error fetching ML insights:', err);
      toast.error('Failed to load AI Insights.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchInsights();
  }, []);

  const clusters = insightsData?.clusters || [];
  const execSummary = insightsData?.executive_summary || {};
  const recommendations = insightsData?.recommendations || [];

  return (
    <div className="space-y-6 animate-fade-in">
      {/* Header Banner */}
      <div className="p-6 rounded-2xl bg-gradient-to-r from-indigo-900 via-purple-900 to-slate-900 text-white shadow-md border border-indigo-800/40 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 mb-2">
            <span className="px-2.5 py-0.5 rounded-full text-[10px] font-extrabold bg-indigo-500/30 text-indigo-200 border border-indigo-400/30 uppercase">
              NLP Topic Modeling & Recommendations Engine
            </span>
          </div>
          <h2 className="text-xl sm:text-2xl font-bold tracking-tight text-white">
            AI Analytics & Topic Discovery
          </h2>
          <p className="text-xs text-indigo-200 mt-1 max-w-2xl leading-relaxed">
            Sentence embedding vectorization and semantic clustering discover emerging customer friction points,
            recurrent bug themes, and actionable operational recommendations without manual tagging.
          </p>
        </div>

        <button
          onClick={fetchInsights}
          disabled={loading}
          className="self-start md:self-auto inline-flex items-center gap-1.5 px-4 py-2 bg-white/10 hover:bg-white/20 text-white rounded-xl text-xs font-semibold backdrop-blur-md transition-colors border border-white/20"
        >
          <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} />
          <span>Refresh Analysis</span>
        </button>
      </div>

      {/* Executive Summary Card */}
      <div className="bg-white p-6 rounded-2xl border border-slate-200/80 shadow-xs space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="p-2 bg-indigo-50 text-indigo-600 rounded-xl">
              <Sparkles className="w-5 h-5" />
            </div>
            <div>
              <h3 className="text-sm font-bold text-slate-900">Executive Feedback Summary</h3>
              <p className="text-xs text-slate-500">Automated Natural Language Synthesis</p>
            </div>
          </div>
          <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-emerald-50 text-emerald-700 border border-emerald-200">
            Current Quarter
          </span>
        </div>

        <div className="p-4 rounded-xl bg-slate-50 border border-slate-100 text-xs sm:text-sm text-slate-700 leading-relaxed">
          {execSummary.executive_summary || 'Analyzing feedback repository...'}
        </div>

        {/* Highlight Bullets */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-2">
          {/* Top Complaints */}
          <div className="p-4 rounded-xl bg-rose-50/60 border border-rose-100">
            <h4 className="text-xs font-bold text-rose-900 mb-2 flex items-center gap-1.5">
              <AlertTriangle className="w-3.5 h-3.5 text-rose-600" />
              Most Common Complaint Subjects
            </h4>
            <ul className="space-y-1.5 text-xs text-rose-800">
              {execSummary.top_complaints?.map((tc, i) => (
                <li key={i} className="flex items-start gap-1.5">
                  <span className="text-rose-400 font-bold">•</span>
                  <span>{tc}</span>
                </li>
              ))}
            </ul>
          </div>

          {/* Positive Highlights */}
          <div className="p-4 rounded-xl bg-emerald-50/60 border border-emerald-100">
            <h4 className="text-xs font-bold text-emerald-900 mb-2 flex items-center gap-1.5">
              <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />
              Top Customer Praises & Strengths
            </h4>
            <ul className="space-y-1.5 text-xs text-emerald-800">
              {execSummary.positive_highlights?.map((ph, i) => (
                <li key={i} className="flex items-start gap-1.5">
                  <span className="text-emerald-500 font-bold">•</span>
                  <span>{ph}</span>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </div>

      {/* Dynamic Topic Clusters Grid */}
      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-base font-bold text-slate-900">Emerging Topic Clusters</h3>
            <p className="text-xs text-slate-500">
              Discovered automatically via KMeans vector clustering and TF-IDF term salience
            </p>
          </div>
          <span className="text-xs font-semibold text-slate-500">
            {clusters.length} Active Themes
          </span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {clusters.map((cluster) => (
            <div
              key={cluster.cluster_id}
              className="bg-white p-5 rounded-2xl border border-slate-200/80 shadow-xs card-hover-glow flex flex-col justify-between"
            >
              <div>
                <div className="flex items-center justify-between mb-3">
                  <span className="p-2 rounded-xl bg-indigo-50 text-indigo-600">
                    <Layers className="w-4 h-4" />
                  </span>
                  <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-slate-100 text-slate-600">
                    Cluster #{cluster.cluster_id + 1}
                  </span>
                </div>

                <h4 className="text-sm font-bold text-slate-900 mb-2">
                  {cluster.theme}
                </h4>

                <p className="text-xs text-slate-500 mb-3">
                  Key terms identified across customer submissions:
                </p>

                <div className="flex flex-wrap gap-1.5">
                  {cluster.keywords?.map((kw, idx) => (
                    <span
                      key={idx}
                      className="px-2 py-0.5 rounded-md bg-slate-100 text-slate-700 text-[11px] font-medium border border-slate-200"
                    >
                      {kw}
                    </span>
                  ))}
                </div>
              </div>

              <div className="pt-4 mt-4 border-t border-slate-100 flex items-center justify-between text-[11px] text-slate-400">
                <span>Model: TF-IDF + SVD/KMeans</span>
                <span className="text-indigo-600 font-semibold">Active</span>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* AI Recommendations Section */}
      <div className="space-y-3">
        <div>
          <h3 className="text-base font-bold text-slate-900">Data-Driven Strategic Recommendations</h3>
          <p className="text-xs text-slate-500">
            Clear distinction between empirical observations and AI-proposed tactical solutions
          </p>
        </div>

        <div className="space-y-4">
          {recommendations.map((rec) => (
            <div
              key={rec.id}
              className="bg-white p-6 rounded-2xl border border-slate-200/80 shadow-xs flex flex-col md:flex-row items-start justify-between gap-6"
            >
              <div className="space-y-3 flex-1">
                <div className="flex flex-wrap items-center gap-2">
                  <span className="px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-indigo-50 text-indigo-700 border border-indigo-200 uppercase">
                    {rec.category}
                  </span>
                  <span
                    className={`px-2 py-0.5 rounded-full text-[10px] font-extrabold ${
                      rec.urgency === 'Critical'
                        ? 'bg-rose-100 text-rose-800'
                        : rec.urgency === 'High'
                        ? 'bg-amber-100 text-amber-800'
                        : 'bg-blue-100 text-blue-800'
                    }`}
                  >
                    {rec.urgency} Urgency
                  </span>
                  <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-purple-100 text-purple-700">
                    AI GENERATED RECOMMENDATION
                  </span>
                </div>

                <h4 className="text-base font-bold text-slate-900">{rec.title}</h4>

                {/* Evidence block */}
                <div className="p-3 rounded-xl bg-slate-50 border border-slate-100 text-xs text-slate-600">
                  <span className="font-bold text-slate-800 block mb-0.5">Empirical Evidence:</span>
                  {rec.evidence}
                </div>

                {/* Actionable recommendation */}
                <div className="text-xs text-slate-700 leading-relaxed">
                  <span className="font-bold text-slate-800">Proposed Action: </span>
                  {rec.recommendation}
                </div>
              </div>

              <div className="md:w-56 p-4 rounded-xl bg-indigo-50/50 border border-indigo-100 text-xs space-y-2 flex-shrink-0">
                <div className="text-[11px] font-bold uppercase text-indigo-900">Estimated Business Impact</div>
                <p className="text-xs font-semibold text-slate-800">{rec.impact}</p>
                <div className="pt-2 border-t border-indigo-100 text-[11px] text-slate-500">
                  Status: <span className="font-bold text-indigo-700">{rec.status}</span>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
