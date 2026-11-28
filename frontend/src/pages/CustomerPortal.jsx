import React, { useState, useEffect } from 'react';
import {
  Send, Sparkles, Search, CheckCircle2, Copy,
  ArrowRight, ShieldCheck, HeartHandshake, AlertCircle,
  HelpCircle, MessageSquare, Clock
} from 'lucide-react';
import { StarRating } from '../components/StarRating';
import {
  SentimentBadge, StatusBadge, PriorityBadge,
  CategoryBadge, EmotionBadge
} from '../components/StatusBadge';
import { feedbackAPI, mlAPI } from '../services/api';
import { useToast } from '../context/ToastContext';

export const CustomerPortal = () => {
  const toast = useToast();
  const [activeTab, setActiveTab] = useState('submit'); // 'submit' or 'track'

  // Submission Form State
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [rating, setRating] = useState(5);
  const [category, setCategory] = useState('Product');
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [submittedFeedback, setSubmittedFeedback] = useState(null);

  // Live AI Sentiment Preview
  const [aiPreview, setAiPreview] = useState(null);
  const [analyzingAi, setAnalyzingAi] = useState(false);

  // Tracking State
  const [trackingIdInput, setTrackingIdInput] = useState('');
  const [trackingResult, setTrackingResult] = useState(null);
  const [trackingLoading, setTrackingLoading] = useState(false);
  const [recentTrackings, setRecentTrackings] = useState(() => {
    const saved = localStorage.getItem('insightai_user_trackings');
    return saved ? JSON.parse(saved) : [];
  });

  const categories = [
    'General', 'Product', 'Technical Support', 'Delivery',
    'Billing', 'Customer Service', 'Suggestions', 'Complaints'
  ];

  // Debounced Live AI Sentiment Inference Preview
  useEffect(() => {
    if (description.trim().length < 10) {
      setAiPreview(null);
      return;
    }

    const timer = setTimeout(async () => {
      try {
        setAnalyzingAi(true);
        const [sentRes, emoRes] = await Promise.all([
          mlAPI.predictSentiment(`${title} ${description}`),
          mlAPI.predictEmotion(`${title} ${description}`)
        ]);
        setAiPreview({
          sentiment: sentRes.data.sentiment,
          confidence: sentRes.data.confidence,
          emotion: emoRes.data.emotion
        });
      } catch (err) {
        // Silently ignore preview errors
      } finally {
        setAnalyzingAi(false);
      }
    }, 600);

    return () => clearTimeout(timer);
  }, [description, title]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!name.trim() || !email.trim() || !title.trim() || !description.trim()) {
      toast.warning('Please fill in all required fields.');
      return;
    }

    try {
      setSubmitting(true);
      const res = await feedbackAPI.submit({
        customer_name: name,
        customer_email: email,
        rating,
        category,
        title,
        description
      });

      const newFeedback = res.data;
      setSubmittedFeedback(newFeedback);

      // Save tracking ID to local storage
      const updatedTrackings = [
        { id: newFeedback.tracking_id, title: newFeedback.title, date: new Date().toLocaleDateString() },
        ...recentTrackings.filter((t) => t.id !== newFeedback.tracking_id)
      ].slice(0, 5);

      setRecentTrackings(updatedTrackings);
      localStorage.setItem('insightai_user_trackings', JSON.stringify(updatedTrackings));

      toast.success('Your feedback was submitted successfully!');
    } catch (err) {
      console.error('Submission failed:', err);
      toast.error('Failed to submit feedback. Please try again.');
    } finally {
      setSubmitting(false);
    }
  };

  const handleTrackLookup = async (idToTrack) => {
    const id = (idToTrack || trackingIdInput).trim();
    if (!id) return;

    try {
      setTrackingLoading(true);
      const res = await feedbackAPI.getByTrackingId(id);
      setTrackingResult(res.data);
    } catch (err) {
      setTrackingResult(null);
      toast.error('No feedback found with this tracking ID.');
    } finally {
      setTrackingLoading(false);
    }
  };

  const copyTrackingId = (id) => {
    navigator.clipboard.writeText(id);
    toast.success('Tracking ID copied to clipboard!');
  };

  const resetForm = () => {
    setTitle('');
    setDescription('');
    setRating(5);
    setAiPreview(null);
    setSubmittedFeedback(null);
  };

  return (
    <div className="max-w-4xl mx-auto px-4 py-8 animate-fade-in space-y-8">
      {/* Hero Header */}
      <div className="text-center space-y-3">
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-indigo-50 text-indigo-700 border border-indigo-200 text-xs font-semibold">
          <Sparkles className="w-3.5 h-3.5" />
          <span>Real-Time AI-Powered Customer Feedback Portal</span>
        </div>
        <h1 className="text-3xl sm:text-4xl font-extrabold text-slate-900 tracking-tight">
          We Value Your Voice
        </h1>
        <p className="text-sm text-slate-600 max-w-xl mx-auto">
          Share your experience, feature requests, or report issues. Our advanced AI pipeline
          instantly categorizes, routes, and escalates your feedback to the right engineering or support team.
        </p>

        {/* Tab Switcher */}
        <div className="flex justify-center pt-2">
          <div className="inline-flex bg-slate-200/80 p-1 rounded-xl">
            <button
              onClick={() => setActiveTab('submit')}
              className={`flex items-center gap-2 px-5 py-2 rounded-lg text-xs font-bold transition-all ${
                activeTab === 'submit'
                  ? 'bg-white text-indigo-700 shadow-sm'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              <Send className="w-3.5 h-3.5" />
              <span>Submit Feedback</span>
            </button>
            <button
              onClick={() => setActiveTab('track')}
              className={`flex items-center gap-2 px-5 py-2 rounded-lg text-xs font-bold transition-all ${
                activeTab === 'track'
                  ? 'bg-white text-indigo-700 shadow-sm'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              <Search className="w-3.5 h-3.5" />
              <span>Track Submission</span>
            </button>
          </div>
        </div>
      </div>

      {/* TAB 1: SUBMIT FEEDBACK */}
      {activeTab === 'submit' && (
        <div className="bg-white rounded-2xl border border-slate-200/80 shadow-md p-6 sm:p-8">
          {submittedFeedback ? (
            /* Confirmation Screen */
            <div className="text-center py-8 space-y-6 animate-fade-in">
              <div className="w-16 h-16 rounded-full bg-emerald-50 text-emerald-600 border border-emerald-200 flex items-center justify-center mx-auto shadow-sm">
                <CheckCircle2 className="w-8 h-8" />
              </div>

              <div>
                <h2 className="text-2xl font-bold text-slate-900">Feedback Submitted Successfully!</h2>
                <p className="text-sm text-slate-500 mt-1">
                  Thank you, <span className="font-semibold text-slate-700">{submittedFeedback.customer_name}</span>. Your ticket has been recorded and processed by InsightAI.
                </p>
              </div>

              {/* Tracking ID Badge Card */}
              <div className="max-w-md mx-auto p-4 rounded-xl bg-slate-50 border border-slate-200 flex items-center justify-between">
                <div>
                  <span className="text-[10px] uppercase font-bold text-slate-400 block">Your Unique Tracking ID</span>
                  <span className="text-lg font-mono font-extrabold text-indigo-700">{submittedFeedback.tracking_id}</span>
                </div>
                <button
                  onClick={() => copyTrackingId(submittedFeedback.tracking_id)}
                  className="px-3 py-1.5 bg-white hover:bg-slate-100 text-slate-700 border border-slate-200 rounded-lg text-xs font-semibold flex items-center gap-1.5 transition-colors shadow-2xs"
                >
                  <Copy className="w-3.5 h-3.5" />
                  <span>Copy</span>
                </button>
              </div>

              {/* AI Inference Recap */}
              {submittedFeedback.prediction && (
                <div className="max-w-md mx-auto p-4 rounded-xl bg-indigo-50/60 border border-indigo-100 text-left space-y-2">
                  <div className="flex items-center justify-between text-xs font-bold text-indigo-900">
                    <span className="flex items-center gap-1.5">
                      <Sparkles className="w-3.5 h-3.5 text-indigo-600" />
                      AI Analysis Result
                    </span>
                    <span className="text-[10px] text-indigo-600">Automated Routing</span>
                  </div>
                  <div className="flex flex-wrap gap-2 pt-1">
                    <SentimentBadge sentiment={submittedFeedback.prediction.sentiment} confidence={submittedFeedback.prediction.sentiment_confidence} />
                    <EmotionBadge emotion={submittedFeedback.prediction.emotion} />
                    <PriorityBadge priority={submittedFeedback.prediction.priority} />
                  </div>
                  <p className="text-[11px] text-slate-500 pt-1">
                    Classified as <span className="font-semibold text-slate-700">{submittedFeedback.prediction.predicted_category}</span>.
                    Support agents have been notified.
                  </p>
                </div>
              )}

              <div className="flex justify-center gap-3 pt-4">
                <button
                  onClick={resetForm}
                  className="px-5 py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl text-xs font-bold shadow-sm transition-colors"
                >
                  Submit Another Feedback
                </button>
                <button
                  onClick={() => {
                    setTrackingIdInput(submittedFeedback.tracking_id);
                    setActiveTab('track');
                    handleTrackLookup(submittedFeedback.tracking_id);
                  }}
                  className="px-5 py-2.5 bg-slate-100 hover:bg-slate-200 text-slate-700 rounded-xl text-xs font-bold transition-colors"
                >
                  Track Live Status
                </button>
              </div>
            </div>
          ) : (
            /* Submission Form */
            <form onSubmit={handleSubmit} className="space-y-6">
              {/* Row 1: Name and Email */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-bold text-slate-700 mb-1.5">
                    Your Full Name <span className="text-rose-500">*</span>
                  </label>
                  <input
                    type="text"
                    required
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    placeholder="e.g. Alex Johnson"
                    className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 bg-slate-50 focus:bg-white transition-all"
                  />
                </div>

                <div>
                  <label className="block text-xs font-bold text-slate-700 mb-1.5">
                    Work or Personal Email <span className="text-rose-500">*</span>
                  </label>
                  <input
                    type="email"
                    required
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    placeholder="alex@company.com"
                    className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 bg-slate-50 focus:bg-white transition-all"
                  />
                </div>
              </div>

              {/* Row 2: Rating and Category */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 p-4 rounded-xl bg-slate-50/70 border border-slate-100">
                <div>
                  <label className="block text-xs font-bold text-slate-700 mb-2">
                    Overall Experience Rating (1 - 5 Stars) <span className="text-rose-500">*</span>
                  </label>
                  <StarRating rating={rating} onChange={setRating} size="md" />
                </div>

                <div>
                  <label className="block text-xs font-bold text-slate-700 mb-1.5">
                    Feedback Domain Category <span className="text-rose-500">*</span>
                  </label>
                  <select
                    value={category}
                    onChange={(e) => setCategory(e.target.value)}
                    className="w-full px-3 py-2 rounded-xl border border-slate-200 text-xs font-semibold focus:outline-none focus:ring-2 focus:ring-indigo-500 bg-white"
                  >
                    {categories.map((c) => (
                      <option key={c} value={c}>{c}</option>
                    ))}
                  </select>
                </div>
              </div>

              {/* Row 3: Title */}
              <div>
                <label className="block text-xs font-bold text-slate-700 mb-1.5">
                  Subject / Summary Title <span className="text-rose-500">*</span>
                </label>
                <input
                  type="text"
                  required
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  placeholder="Summarize your experience or issue in one sentence..."
                  className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 bg-slate-50 focus:bg-white transition-all"
                />
              </div>

              {/* Row 4: Detailed Description */}
              <div>
                <div className="flex justify-between items-center mb-1.5">
                  <label className="block text-xs font-bold text-slate-700">
                    Detailed Feedback Description <span className="text-rose-500">*</span>
                  </label>
                  {analyzingAi && (
                    <span className="text-[11px] text-indigo-600 flex items-center gap-1 font-semibold animate-pulse">
                      <Sparkles className="w-3 h-3" />
                      Analyzing with AI...
                    </span>
                  )}
                </div>
                <textarea
                  rows={4}
                  required
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  placeholder="Tell us what happened, steps to reproduce, or suggestions for enhancement..."
                  className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 bg-slate-50 focus:bg-white transition-all leading-relaxed"
                />

                {/* Real-time AI Sentiment Preview Indicator */}
                {aiPreview && (
                  <div className="mt-2 p-3 rounded-xl bg-gradient-to-r from-indigo-50/70 to-purple-50/70 border border-indigo-100 flex items-center justify-between animate-fade-in">
                    <div className="flex items-center gap-2">
                      <Sparkles className="w-4 h-4 text-indigo-600" />
                      <span className="text-xs font-semibold text-indigo-950">
                        Live AI Perception:
                      </span>
                      <SentimentBadge sentiment={aiPreview.sentiment} confidence={aiPreview.confidence} />
                      <EmotionBadge emotion={aiPreview.emotion} />
                    </div>
                    <span className="text-[10px] text-slate-400 font-medium">Real-time model preview</span>
                  </div>
                )}
              </div>

              {/* Submit Button */}
              <div className="pt-2">
                <button
                  type="submit"
                  disabled={submitting}
                  className="w-full py-3 bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-700 hover:to-purple-700 text-white font-bold text-sm rounded-xl shadow-md shadow-indigo-600/20 transition-all flex items-center justify-center gap-2 disabled:opacity-50"
                >
                  <Send className="w-4 h-4" />
                  <span>{submitting ? 'Processing via InsightAI Pipeline...' : 'Submit Feedback'}</span>
                </button>
              </div>
            </form>
          )}
        </div>
      )}

      {/* TAB 2: TRACK FEEDBACK */}
      {activeTab === 'track' && (
        <div className="bg-white rounded-2xl border border-slate-200/80 shadow-md p-6 sm:p-8 space-y-6">
          <div>
            <h2 className="text-lg font-bold text-slate-900">Track Feedback Status</h2>
            <p className="text-xs text-slate-500">
              Enter your unique feedback tracking code (e.g. <span className="font-mono font-bold text-indigo-600">FB-A8B9C1</span>) to view real-time lifecycle updates.
            </p>
          </div>

          <form
            onSubmit={(e) => {
              e.preventDefault();
              handleTrackLookup();
            }}
            className="flex gap-2"
          >
            <div className="relative flex-1">
              <Search className="w-4 h-4 absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-400" />
              <input
                type="text"
                value={trackingIdInput}
                onChange={(e) => setTrackingIdInput(e.target.value.toUpperCase())}
                placeholder="Enter Tracking ID (e.g. FB-XXXXXX)..."
                className="w-full pl-10 pr-4 py-2.5 rounded-xl border border-slate-200 font-mono text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 bg-slate-50 focus:bg-white"
              />
            </div>
            <button
              type="submit"
              disabled={trackingLoading || !trackingIdInput.trim()}
              className="px-5 py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white font-bold text-xs rounded-xl shadow-sm transition-colors disabled:opacity-50 flex items-center gap-1.5"
            >
              {trackingLoading ? 'Searching...' : 'Lookup Ticket'}
            </button>
          </form>

          {/* Quick Select from Recent Trackings */}
          {recentTrackings.length > 0 && (
            <div className="pt-2 text-xs">
              <span className="text-slate-500 font-semibold mr-2">Recent Submissions:</span>
              <div className="flex flex-wrap gap-2 mt-1.5">
                {recentTrackings.map((rt) => (
                  <button
                    key={rt.id}
                    onClick={() => {
                      setTrackingIdInput(rt.id);
                      handleTrackLookup(rt.id);
                    }}
                    className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-slate-100 hover:bg-indigo-50 text-slate-700 hover:text-indigo-700 font-mono text-[11px] border border-slate-200 transition-colors"
                  >
                    <span>{rt.id}</span>
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Tracking Result Card */}
          {trackingResult && (
            <div className="p-6 rounded-2xl border border-indigo-100 bg-slate-50/70 space-y-6 animate-fade-in">
              <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-3 pb-4 border-b border-slate-200">
                <div>
                  <div className="flex items-center gap-2">
                    <span className="font-mono text-xs font-bold px-2 py-0.5 rounded bg-indigo-100 text-indigo-700">
                      {trackingResult.tracking_id}
                    </span>
                    <h3 className="text-base font-bold text-slate-900">{trackingResult.title}</h3>
                  </div>
                  <p className="text-xs text-slate-500 mt-1">
                    Submitted on {new Date(trackingResult.created_at).toLocaleDateString()} by {trackingResult.customer_name}
                  </p>
                </div>
                <StatusBadge status={trackingResult.status} />
              </div>

              {/* Status Stepper Progression */}
              <div>
                <span className="text-xs font-bold uppercase text-slate-500 block mb-3">Status Progression</span>
                <div className="grid grid-cols-5 gap-2 text-center text-xs">
                  {['Pending', 'Under Review', 'In Progress', 'Resolved', 'Closed'].map((s, idx) => {
                    const statusOrder = ['Pending', 'Under Review', 'In Progress', 'Resolved', 'Closed'];
                    const currentIdx = statusOrder.indexOf(trackingResult.status);
                    const isDone = currentIdx >= idx;
                    const isCurrent = currentIdx === idx;

                    return (
                      <div key={s} className="flex flex-col items-center">
                        <div
                          className={`w-8 h-8 rounded-full flex items-center justify-center font-bold text-xs mb-1.5 transition-all ${
                            isCurrent
                              ? 'bg-indigo-600 text-white ring-4 ring-indigo-100 shadow-sm'
                              : isDone
                              ? 'bg-emerald-500 text-white'
                              : 'bg-slate-200 text-slate-500'
                          }`}
                        >
                          {isDone ? '✓' : idx + 1}
                        </div>
                        <span className={`text-[11px] font-semibold ${isCurrent ? 'text-indigo-700' : 'text-slate-600'}`}>
                          {s}
                        </span>
                      </div>
                    );
                  })}
                </div>
              </div>

              {/* Summary Description */}
              <div className="p-4 bg-white rounded-xl border border-slate-200/80 text-xs text-slate-700 leading-relaxed">
                <span className="font-bold text-slate-800 block mb-1">Feedback Description:</span>
                {trackingResult.description}
              </div>

              {/* Lifecycle Updates */}
              {trackingResult.status_history?.length > 0 && (
                <div>
                  <span className="text-xs font-bold uppercase text-slate-500 block mb-2">Team Activity Log</span>
                  <div className="space-y-2">
                    {trackingResult.status_history.map((h) => (
                      <div key={h.id} className="p-3 bg-white rounded-lg border border-slate-200 text-xs flex justify-between items-center">
                        <div>
                          <span className="font-bold text-slate-800">{h.new_status}</span>
                          <p className="text-slate-500 text-[11px]">{h.comment}</p>
                        </div>
                        <span className="text-[10px] text-slate-400">
                          {new Date(h.created_at).toLocaleString()}
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  );
};
