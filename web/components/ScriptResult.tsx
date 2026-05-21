'use client';

import { useState } from 'react';
import { Copy, Check, Star, Lightbulb, ChevronDown, ChevronUp } from 'lucide-react';

interface ScriptVersion {
  version: string;
  style: string;
  content: string;
  rating: number;
  tips: string[];
  structure: string;
}

interface ScriptResultProps {
  versions: ScriptVersion[];
  productName: string;
}

const TEMPLATE_COLORS: Record<string, string> = {
  '痛点反转型（激进）': 'bg-red-50 text-red-700 border-red-200',
  '场景代入型（温和）': 'bg-blue-50 text-blue-700 border-blue-200',
  '信任背书型（权威）': 'bg-amber-50 text-amber-700 border-amber-200',
  '综合版本': 'bg-purple-50 text-purple-700 border-purple-200',
};

function RatingStars({ rating }: { rating: number }) {
  const fullStars = Math.floor(rating / 20);
  return (
    <div className="flex items-center gap-1">
      {[1, 2, 3, 4, 5].map((i) => (
        <Star
          key={i}
          size={14}
          className={i <= fullStars ? 'fill-yellow-400 text-yellow-400' : 'text-slate-300'}
        />
      ))}
      <span className="text-xs text-slate-500 ml-1">{rating}分</span>
    </div>
  );
}

function ScriptCard({ version, index }: { version: ScriptVersion; index: number }) {
  const [copied, setCopied] = useState(false);
  const [expanded, setExpanded] = useState(true);
  const [showTips, setShowTips] = useState(false);

  const colorClass = TEMPLATE_COLORS[version.style] || TEMPLATE_COLORS['综合版本'];

  const handleCopy = async () => {
    await navigator.clipboard.writeText(version.content);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  // 清理内容，移除可能的 markdown 格式标记
  const cleanContent = version.content
    .replace(/\*{1,2}/g, '')
    .replace(/^#{1,6}\s*/gm, '')
    .replace(/^>\s*/gm, '');

  return (
    <div className="bg-white rounded-xl border border-slate-200 overflow-hidden animate-fade-in">
      {/* Header */}
      <div className="px-4 py-3 border-b border-slate-100 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <span className={`text-xs px-2 py-0.5 rounded-full border ${colorClass}`}>
            {version.version} · {version.style}
          </span>
          <RatingStars rating={version.rating} />
        </div>
        <div className="flex items-center gap-1">
          <button
            onClick={handleCopy}
            className="p-1.5 text-slate-400 hover:text-slate-600 hover:bg-slate-100 rounded-lg transition-colors"
            title="复制脚本"
          >
            {copied ? <Check size={16} className="text-green-500" /> : <Copy size={16} />}
          </button>
          <button
            onClick={() => setExpanded(!expanded)}
            className="p-1.5 text-slate-400 hover:text-slate-600 hover:bg-slate-100 rounded-lg transition-colors"
          >
            {expanded ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
          </button>
        </div>
      </div>

      {/* Content */}
      {expanded && (
        <>
          <div className="px-4 py-4">
            <div className="script-content text-sm text-slate-700 font-mono bg-slate-50 p-4 rounded-lg">
              {cleanContent}
            </div>
          </div>

          {/* Structure */}
          {version.structure && version.structure !== '待分析' && (
            <div className="px-4 pb-2">
              <div className="text-xs text-slate-500 bg-slate-50 px-3 py-2 rounded-lg">
                <span className="font-medium">结构公式：</span>{version.structure}
              </div>
            </div>
          )}

          {/* Tips */}
          <div className="px-4 pb-4">
            <button
              onClick={() => setShowTips(!showTips)}
              className="flex items-center gap-1 text-xs text-primary-600 hover:text-primary-700 transition-colors"
            >
              <Lightbulb size={12} />
              拍摄建议 {showTips ? '▲' : '▼'}
            </button>
            {showTips && (
              <ul className="mt-2 space-y-1">
                {version.tips.map((tip, i) => (
                  <li key={i} className="text-xs text-slate-500 flex items-start gap-1.5">
                    <span className="text-primary-400 mt-0.5">•</span>
                    {tip}
                  </li>
                ))}
              </ul>
            )}
          </div>
        </>
      )}
    </div>
  );
}

export default function ScriptResult({ versions, productName }: ScriptResultProps) {
  return (
    <div className="space-y-4 mt-6">
      <div className="flex items-center justify-between">
        <h3 className="text-sm font-medium text-slate-700">
          「{productName}」脚本生成结果
        </h3>
        <span className="text-xs text-slate-400">{versions.length} 个版本</span>
      </div>
      {versions.map((version, index) => (
        <ScriptCard key={index} version={version} index={index} />
      ))}
    </div>
  );
}
