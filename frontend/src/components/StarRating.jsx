import React from 'react';
import { Star } from 'lucide-react';

export const StarRating = ({ rating, onChange, readonly = false, size = 'md' }) => {
  const starSizes = {
    sm: 'w-3.5 h-3.5',
    md: 'w-5 h-5',
    lg: 'w-7 h-7',
  };

  const currentSize = starSizes[size] || starSizes.md;

  return (
    <div className="flex items-center gap-1">
      {[1, 2, 3, 4, 5].map((star) => (
        <button
          key={star}
          type="button"
          disabled={readonly}
          onClick={() => onChange && onChange(star)}
          className={`${readonly ? 'cursor-default' : 'cursor-pointer hover:scale-110'} transition-transform focus:outline-none`}
        >
          <Star
            className={`${currentSize} ${
              star <= rating
                ? 'text-amber-400 fill-amber-400'
                : 'text-slate-300'
            }`}
          />
        </button>
      ))}
      {readonly && (
        <span className="ml-1 text-xs font-bold text-slate-600">
          {rating}.0
        </span>
      )}
    </div>
  );
};
