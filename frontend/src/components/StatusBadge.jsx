import React from 'react';

export const SentimentBadge = ({ sentiment, confidence }) => {
  const map = {
    Positive: 'bg-emerald-50 text-emerald-700 border-emerald-200',
    Negative: 'bg-rose-50 text-rose-700 border-rose-200',
    Neutral: 'bg-slate-100 text-slate-700 border-slate-200',
  };

  const style = map[sentiment] || map.Neutral;

  return (
    <span className={`inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-xs font-semibold border ${style}`}>
      <span className={`w-1.5 h-1.5 rounded-full ${sentiment === 'Positive' ? 'bg-emerald-500' : sentiment === 'Negative' ? 'bg-rose-500' : 'bg-slate-400'}`}></span>
      {sentiment}
      {confidence !== undefined && (
        <span className="opacity-75 font-normal text-[10px]">({Math.round(confidence * 100)}%)</span>
      )}
    </span>
  );
};

export const PriorityBadge = ({ priority }) => {
  const map = {
    Critical: 'bg-rose-100 text-rose-800 border-rose-300 font-bold',
    High: 'bg-amber-100 text-amber-800 border-amber-300 font-semibold',
    Medium: 'bg-blue-50 text-blue-700 border-blue-200 font-medium',
    Low: 'bg-emerald-50 text-emerald-700 border-emerald-200 font-medium',
  };

  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-md text-xs border ${map[priority] || map.Medium}`}>
      {priority}
    </span>
  );
};

export const StatusBadge = ({ status }) => {
  const map = {
    Pending: 'bg-amber-50 text-amber-700 border-amber-200',
    'Under Review': 'bg-indigo-50 text-indigo-700 border-indigo-200',
    'In Progress': 'bg-blue-50 text-blue-700 border-blue-200',
    Resolved: 'bg-emerald-50 text-emerald-700 border-emerald-200',
    Closed: 'bg-slate-100 text-slate-600 border-slate-200',
  };

  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${map[status] || map.Pending}`}>
      {status}
    </span>
  );
};

export const EmotionBadge = ({ emotion }) => {
  const map = {
    Anger: 'bg-red-50 text-red-700 border-red-200',
    Frustration: 'bg-orange-50 text-orange-700 border-orange-200',
    Disappointment: 'bg-purple-50 text-purple-700 border-purple-200',
    Satisfaction: 'bg-teal-50 text-teal-700 border-teal-200',
    Happiness: 'bg-emerald-50 text-emerald-700 border-emerald-200',
    Sadness: 'bg-blue-50 text-blue-700 border-blue-200',
  };

  return (
    <span className={`inline-flex items-center px-2 py-0.5 rounded-md text-xs font-medium border ${map[emotion] || 'bg-slate-50 text-slate-700 border-slate-200'}`}>
      {emotion}
    </span>
  );
};

export const CategoryBadge = ({ category }) => {
  return (
    <span className="inline-flex items-center px-2 py-0.5 rounded-md text-xs font-medium bg-slate-100 text-slate-700 border border-slate-200">
      {category}
    </span>
  );
};
