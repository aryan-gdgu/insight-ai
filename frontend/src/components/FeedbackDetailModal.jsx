import React, { useState, useEffect } from 'react';
import {
  X, User, Mail, Calendar, Tag, ShieldAlert,
  Send, Clock, CheckCircle2, AlertCircle, MessageSquare
} from 'lucide-react';
import { StarRating } from './StarRating';
import {
  SentimentBadge, PriorityBadge, StatusBadge,
  EmotionBadge, CategoryBadge
} from './StatusBadge';
import { feedbackAPI, agentsAPI } from '../services/api';
import { useToast } from '../context/ToastContext';

export const FeedbackDetailModal = ({ feedbackId, onClose, onUpdated }) => {
  const toast = useToast();
  const [feedback, setFeedback] = useState(null);
  const [loading, setLoading] = useState(true);
  const [agents, setAgents] = useState([]);
  const [selectedAgent, setSelectedAgent] = useState('');
  const [selectedStatus, setSelectedStatus] = useState('');
  const [statusComment, setStatusComment] = useState('');
  const [noteContent, setNoteContent] = useState('');
  const [submittingNote, setSubmittingNote] = useState(false);
  const [updatingStatus, setUpdatingStatus] = useState(false);

  useEffect(() => {
    if (!feedbackId) return;

    const fetchDetails = async () => {
      try {
        setLoading(true);
        const [fbRes, agentsRes] = await Promise.all([
          feedbackAPI.getById(feedbackId),
          agentsAPI.list()
        ]);
        setFeedback(fbRes.data);
        setSelectedStatus(fbRes.data.status);
        setAgents(agentsRes.data);
      } catch (err) {
        toast.error('Failed to load feedback details.');
      } finally {
        setLoading(false);
      }
    };

    fetchDetails();
  }, [feedbackId]);

  const handleStatusChange = async (e) => {
    e.preventDefault();
    if (!selectedStatus) return;

    try {
      setUpdatingStatus(true);
      const res = await feedbackAPI.updateStatus(feedback.id, {
        status: selectedStatus,
        comment: statusComment || `Status changed to ${selectedStatus}`
      });
      setFeedback(res.data);
      setStatusComment('');
      toast.success(`Feedback status updated to ${selectedStatus}.`);
      if (onUpdated) onUpdated(res.data);
    } catch (err) {
      toast.error('Error updating status.');
    } finally {
      setUpdatingStatus(false);
    }
  };

  const handleAssignAgent = async (e) => {
    e.preventDefault();
    if (!selectedAgent) return;

    try {
      const res = await feedbackAPI.assignAgent(feedback.id, {
        agent_id: parseInt(selectedAgent),
        notes: `Assigned via management console.`
      });
      setFeedback(res.data);
      toast.success('Support agent assigned successfully.');
      if (onUpdated) onUpdated(res.data);
    } catch (err) {
      toast.error('Error assigning agent.');
    }
  };

  const handleAddNote = async (e) => {
    e.preventDefault();
    if (!noteContent.trim()) return;

    try {
      setSubmittingNote(true);
      const res = await feedbackAPI.addNote(feedback.id, {
        content: noteContent,
        is_private: true
      });
      setFeedback((prev) => ({
        ...prev,
        internal_notes: [...(prev.internal_notes || []), res.data]
      }));
      setNoteContent('');
      toast.success('Internal team note added.');
    } catch (err) {
      toast.error('Failed to add note.');
    } finally {
      setSubmittingNote(false);
    }
  };

  if (!feedbackId) return null;

  return (
    <div className="fixed inset-0 z-50 overflow-y-auto bg-slate-900/60 backdrop-blur-sm flex justify-center items-center p-4">
      <div className="bg-white rounded-2xl shadow-2xl border border-slate-200 w-full max-w-4xl max-h-[92vh] flex flex-col animate-fade-in overflow-hidden">
        {/* Header */}
        <div className="px-6 py-4 border-b border-slate-200 flex items-center justify-between bg-slate-50/80">
          <div className="flex items-center gap-3">
            <span className="font-mono text-xs font-bold px-2 py-1 bg-indigo-50 text-indigo-700 border border-indigo-200 rounded-md">
              {feedback?.tracking_id || 'FB-LOADING'}
            </span>
            <h2 className="text-lg font-bold text-slate-900 truncate max-w-md">
              {loading ? 'Loading feedback...' : feedback?.title}
            </h2>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-slate-400 hover:text-slate-600 hover:bg-slate-200/60 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Modal Body */}
        {loading ? (
          <div className="p-10 flex flex-col items-center justify-center gap-3 text-slate-400">
            <div className="w-8 h-8 border-3 border-indigo-600 border-t-transparent rounded-full animate-spin"></div>
            <p className="text-sm">Loading complete feedback & AI inference intelligence...</p>
          </div>
        ) : (
          <div className="flex-1 overflow-y-auto p-6 grid grid-cols-1 md:grid-cols-3 gap-6">
            {/* Left 2 Cols: Content & Insights */}
            <div className="md:col-span-2 space-y-6">
              {/* Customer Feedback Card */}
              <div className="p-5 rounded-xl border border-slate-200 bg-white shadow-sm space-y-4">
                <div className="flex justify-between items-start">
                  <div>
                    <h3 className="text-base font-bold text-slate-900">{feedback.title}</h3>
                    <div className="flex items-center gap-3 mt-1 text-xs text-slate-500">
                      <span className="flex items-center gap-1">
                        <User className="w-3.5 h-3.5" />
                        {feedback.customer_name}
                      </span>
                      <span className="flex items-center gap-1">
                        <Mail className="w-3.5 h-3.5" />
                        {feedback.customer_email}
                      </span>
                      <span className="flex items-center gap-1">
                        <Calendar className="w-3.5 h-3.5" />
                        {new Date(feedback.created_at).toLocaleDateString()}
                      </span>
                    </div>
                  </div>
                  <StarRating rating={feedback.rating} readonly size="sm" />
                </div>

                <div className="p-4 rounded-lg bg-slate-50 border border-slate-100 text-sm text-slate-700 leading-relaxed whitespace-pre-wrap">
                  {feedback.description}
                </div>

                <div className="flex flex-wrap gap-2 pt-2 border-t border-slate-100">
                  <CategoryBadge category={feedback.category} />
                  <StatusBadge status={feedback.status} />
                </div>
              </div>

              {/* AI Multi-Task Prediction Card */}
              {feedback.prediction && (
                <div className="p-5 rounded-xl border border-indigo-100 bg-gradient-to-br from-indigo-50/50 to-purple-50/30 shadow-sm space-y-4">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <span className="w-2 h-2 rounded-full bg-indigo-600"></span>
                      <h4 className="text-xs font-bold uppercase tracking-wider text-indigo-900">
                        AI Inference Breakdown
                      </h4>
                    </div>
                    <span className="text-[10px] text-indigo-600 font-mono">
                      v{feedback.prediction.model_version}
                    </span>
                  </div>

                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                    <div className="p-3 bg-white rounded-lg border border-slate-200/80 shadow-xs">
                      <span className="text-[10px] font-semibold text-slate-400 block uppercase">Sentiment</span>
                      <div className="mt-1">
                        <SentimentBadge sentiment={feedback.prediction.sentiment} confidence={feedback.prediction.sentiment_confidence} />
                      </div>
                    </div>

                    <div className="p-3 bg-white rounded-lg border border-slate-200/80 shadow-xs">
                      <span className="text-[10px] font-semibold text-slate-400 block uppercase">Emotion</span>
                      <div className="mt-1">
                        <EmotionBadge emotion={feedback.prediction.emotion} />
                      </div>
                    </div>

                    <div className="p-3 bg-white rounded-lg border border-slate-200/80 shadow-xs">
                      <span className="text-[10px] font-semibold text-slate-400 block uppercase">Priority</span>
                      <div className="mt-1">
                        <PriorityBadge priority={feedback.prediction.priority} />
                      </div>
                    </div>

                    <div className="p-3 bg-white rounded-lg border border-slate-200/80 shadow-xs">
                      <span className="text-[10px] font-semibold text-slate-400 block uppercase">Topic Theme</span>
                      <span className="text-xs font-bold text-slate-800 mt-1 block truncate">
                        {feedback.prediction.topic_theme}
                      </span>
                    </div>
                  </div>

                  {feedback.prediction.sentiment_probabilities && (
                    <div className="pt-2 text-xs space-y-1.5">
                      <span className="text-[11px] font-semibold text-slate-500">Confidence Probabilities:</span>
                      <div className="grid grid-cols-3 gap-2">
                        {Object.entries(feedback.prediction.sentiment_probabilities).map(([cls, val]) => (
                          <div key={cls} className="flex items-center justify-between bg-white px-2.5 py-1 rounded border border-slate-200 text-[11px]">
                            <span className="text-slate-600">{cls}</span>
                            <span className="font-bold text-slate-800">{Math.round(val * 100)}%</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              )}

              {/* Internal Notes Feed */}
              <div className="p-5 rounded-xl border border-slate-200 bg-white shadow-sm space-y-4">
                <div className="flex items-center gap-2">
                  <MessageSquare className="w-4 h-4 text-indigo-600" />
                  <h4 className="text-xs font-bold uppercase tracking-wider text-slate-800">
                    Internal Support Notes ({feedback.internal_notes?.length || 0})
                  </h4>
                </div>

                <div className="space-y-3 max-h-48 overflow-y-auto pr-1">
                  {feedback.internal_notes?.length > 0 ? (
                    feedback.internal_notes.map((note) => (
                      <div key={note.id} className="p-3 bg-slate-50 rounded-lg border border-slate-100 text-xs space-y-1">
                        <div className="flex justify-between text-slate-400">
                          <span className="font-semibold text-slate-700">{note.author_name}</span>
                          <span>{new Date(note.created_at).toLocaleString()}</span>
                        </div>
                        <p className="text-slate-700 leading-normal">{note.content}</p>
                      </div>
                    ))
                  ) : (
                    <p className="text-xs text-slate-400 italic">No internal notes added yet.</p>
                  )}
                </div>

                {/* Add Note Form */}
                <form onSubmit={handleAddNote} className="flex gap-2 pt-2">
                  <input
                    type="text"
                    value={noteContent}
                    onChange={(e) => setNoteContent(e.target.value)}
                    placeholder="Add team internal note (not visible to customer)..."
                    className="flex-1 px-3 py-2 text-xs rounded-lg border border-slate-200 focus:outline-none focus:ring-2 focus:ring-indigo-500"
                  />
                  <button
                    type="submit"
                    disabled={submittingNote || !noteContent.trim()}
                    className="px-3.5 py-2 bg-slate-900 text-white rounded-lg text-xs font-semibold hover:bg-slate-800 transition-colors disabled:opacity-50 flex items-center gap-1.5"
                  >
                    <Send className="w-3 h-3" />
                    <span>Add</span>
                  </button>
                </form>
              </div>
            </div>

            {/* Right 1 Col: Actions, Assignment & Timeline */}
            <div className="space-y-6">
              {/* Status Update Card */}
              <div className="p-5 rounded-xl border border-slate-200 bg-white shadow-sm space-y-3">
                <h4 className="text-xs font-bold uppercase tracking-wider text-slate-800">
                  Update Ticket Status
                </h4>
                <form onSubmit={handleStatusChange} className="space-y-3">
                  <select
                    value={selectedStatus}
                    onChange={(e) => setSelectedStatus(e.target.value)}
                    className="w-full px-3 py-2 text-xs rounded-lg border border-slate-200 font-semibold focus:outline-none focus:ring-2 focus:ring-indigo-500 bg-slate-50"
                  >
                    <option value="Pending">Pending</option>
                    <option value="Under Review">Under Review</option>
                    <option value="In Progress">In Progress</option>
                    <option value="Resolved">Resolved</option>
                    <option value="Closed">Closed</option>
                  </select>

                  <input
                    type="text"
                    value={statusComment}
                    onChange={(e) => setStatusComment(e.target.value)}
                    placeholder="Reason or update comment..."
                    className="w-full px-3 py-1.5 text-xs rounded-lg border border-slate-200 focus:outline-none focus:ring-2 focus:ring-indigo-500"
                  />

                  <button
                    type="submit"
                    disabled={updatingStatus || selectedStatus === feedback.status}
                    className="w-full py-2 bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-semibold rounded-lg shadow-sm transition-colors disabled:opacity-50"
                  >
                    {updatingStatus ? 'Updating...' : 'Save Status'}
                  </button>
                </form>
              </div>

              {/* Support Agent Assignment */}
              <div className="p-5 rounded-xl border border-slate-200 bg-white shadow-sm space-y-3">
                <h4 className="text-xs font-bold uppercase tracking-wider text-slate-800">
                  Assign Support Agent
                </h4>
                <div className="text-xs text-slate-600 mb-2">
                  Current: <span className="font-semibold">{feedback.assigned_agent || 'Unassigned'}</span>
                </div>
                <form onSubmit={handleAssignAgent} className="space-y-3">
                  <select
                    value={selectedAgent}
                    onChange={(e) => setSelectedAgent(e.target.value)}
                    className="w-full px-3 py-2 text-xs rounded-lg border border-slate-200 focus:outline-none focus:ring-2 focus:ring-indigo-500 bg-slate-50"
                  >
                    <option value="">Select an agent...</option>
                    {agents.map((ag) => (
                      <option key={ag.id} value={ag.id}>
                        {ag.full_name} ({ag.department} - {ag.tier})
                      </option>
                    ))}
                  </select>

                  <button
                    type="submit"
                    disabled={!selectedAgent}
                    className="w-full py-2 bg-slate-900 hover:bg-slate-800 text-white text-xs font-semibold rounded-lg shadow-sm transition-colors disabled:opacity-50"
                  >
                    Assign Agent
                  </button>
                </form>
              </div>

              {/* Status Progression Timeline */}
              <div className="p-5 rounded-xl border border-slate-200 bg-white shadow-sm space-y-3">
                <h4 className="text-xs font-bold uppercase tracking-wider text-slate-800">
                  Lifecycle History
                </h4>
                <div className="space-y-3 max-h-48 overflow-y-auto text-xs">
                  {feedback.status_history?.map((h, i) => (
                    <div key={h.id} className="relative pl-4 border-l-2 border-indigo-200 pb-2">
                      <span className="absolute -left-1.5 top-0 w-3 h-3 rounded-full bg-indigo-600 border-2 border-white"></span>
                      <span className="font-bold text-slate-800">{h.new_status}</span>
                      <p className="text-[11px] text-slate-500">{h.comment}</p>
                      <span className="text-[10px] text-slate-400">
                        {new Date(h.created_at).toLocaleString()}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
