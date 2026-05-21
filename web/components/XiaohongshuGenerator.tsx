'use client';

import { useState, useEffect } from 'react';
import { Sparkles, Loader2, Wand2, Copy, Check, Image, Tag } from 'lucide-react';

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
const AUTH_TOKEN = 'demo_token_for_testing_only';

interface QuotaInfo {
  daily_quota_used: number;
  daily_quota_total: number;
  daily_quota_remaining: number;
  subscription_status: string;
}

interface TitleVersion {
  version: string;
  style: string;
  title: string;
  hook_analysis: string;
}

interface Tag {
  tag: string;
  category: string;
  heat: string;
}

interface ImageSuggestion {
  image_number: number;
  title: string;
  description: string;
  composition: string;
  color_tone: string;
  text_layout: string;
}

interface XiaohongshuResult {
  product_name: string;
  template_type: string;
  titles: TitleVersion[];
  content: string;
  tags: Tag[];
  image_suggestions: ImageSuggestion[];
}

const STYLES = [
  { id: 'emotional', name: '情绪化', icon: '😱', desc: '强烈情绪引发共鸣' },
  { id: 'dry_goods', name: '干货型', icon: '📚', desc: '数字+结果承诺价值' },
  { id: 'suspense', name: '悬念型', icon: '🤔', desc: '反常识留悬念' },
];

export default function XiaohongshuGenerator() {
  const [templateType, setTemplateType] = useState('emotional');
  const [productName, setProductName] = useState('');
  const [sellingPoints, setSellingPoints] = useState('');
  const [targetAudience, setTargetAudience] = useState('');
  const [price, setPrice] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState<XiaohongshuResult | null>(null);
  const [copied, setCopied] = useState<string | null>(null);
  const [quota, setQuota] = useState<QuotaInfo | null>(null);

  useEffect(() => {
    fetchQuota();
  }, []);

  const fetchQuota = async () => {
    try {
      const res = await fetch(`${API_BASE}/auth/quota`, {
        headers: { 'x-token': AUTH_TOKEN },
      });
      if (res.ok) {
        const data = await res.json();
        setQuota(data);
      }
    } catch { /* silent */ }
  };

  const handleSubmit = async () => {
    if (!productName.trim()) { setError('请输入产品名称'); return; }
    if (!sellingPoints.trim()) { setError('请输入核心卖点'); return; }
    if (!targetAudience.trim()) { setError('请输入目标人群'); return; }

    setLoading(true);
    setError('');

    try {
      const res = await fetch(`${API_BASE}/xiaohongshu/generate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'x-token': AUTH_TOKEN },
        body: JSON.stringify({
          template_type: templateType,
          product_name: productName,
          selling_points: sellingPoints,
          target_audience: targetAudience,
          price: price || undefined,
        }),
      });

      if (res.status === 429) {
        const err = await res.json();
        throw new Error(err.detail || '今日配额已用完');
      }
      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || '生成失败');
      }

      const data = await res.json();
      setResult(data);
      fetchQuota();
    } catch (e: any) {
      setError(e.message || '网络错误');
    } finally {
      setLoading(false);
    }
  };

  const copyText = async (text: string, key: string) => {
    await navigator.clipboard.writeText(text);
    setCopied(key);
    setTimeout(() => setCopied(null), 2000);
  };

  const fillDemo = () => {
    setTemplateType('emotional');
    setProductName('便携式挂烫机');
    setSellingPoints('3秒出蒸汽，巴掌大小，不伤真丝衣物');
    setTargetAudience('租房党、出差族、精致宝妈');
    setPrice('79');
  };

  const getHeatColor = (heat: string) => {
    switch (heat) {
      case '高': return 'bg-red-100 text-red-700';
      case '中': return 'bg-amber-100 text-amber-700';
      default: return 'bg-slate-100 text-slate-600';
    }
  };

  return (
    <div className="space-y-6">
      {/* Style Selection */}
      <div>
        <label className="block text-sm font-medium text-slate-700 mb-2">选择标题风格</label>
        <div className="grid grid-cols-3 gap-3">
          {STYLES.map((s) => (
            <button
              key={s.id}
              onClick={() => setTemplateType(s.id)}
              className={`p-3 rounded-xl border-2 text-left transition-all ${
                templateType === s.id
                  ? 'border-primary-500 bg-primary-50'
                  : 'border-slate-200 bg-white hover:border-slate-300'
              }`}
            >
              <div className="flex items-center gap-2 mb-1">
                <span className="text-lg">{s.icon}</span>
                <span className={`text-sm font-medium ${templateType === s.id ? 'text-primary-700' : 'text-slate-700'}`}>
                  {s.name}
                </span>
              </div>
              <p className="text-xs text-slate-400">{s.desc}</p>
            </button>
          ))}
        </div>
      </div>

      {/* Form */}
      <div className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">产品名称 <span className="text-red-400">*</span></label>
          <input
            type="text" value={productName}
            onChange={(e) => setProductName(e.target.value)}
            placeholder="例如：便携式挂烫机"
            className="w-full px-3 py-2.5 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary-200 focus:border-primary-400"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">核心卖点 <span className="text-red-400">*</span></label>
          <textarea
            value={sellingPoints}
            onChange={(e) => setSellingPoints(e.target.value)}
            placeholder="例如：3秒出蒸汽，巴掌大小，不伤真丝衣物"
            rows={2}
            className="w-full px-3 py-2.5 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary-200 focus:border-primary-400 resize-none"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">目标人群 <span className="text-red-400">*</span></label>
          <input
            type="text" value={targetAudience}
            onChange={(e) => setTargetAudience(e.target.value)}
            placeholder="例如：租房党、出差族、精致宝妈"
            className="w-full px-3 py-2.5 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary-200 focus:border-primary-400"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">产品价格 <span className="text-slate-400 font-normal">（可选）</span></label>
          <div className="relative">
            <span className="absolute left-3 top-1/2 -translate-y-1/2 text-sm text-slate-400">¥</span>
            <input
              type="text" value={price}
              onChange={(e) => setPrice(e.target.value)}
              placeholder="79"
              className="w-full pl-7 pr-3 py-2.5 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary-200 focus:border-primary-400"
            />
          </div>
        </div>
      </div>

      {/* Quota */}
      {quota && (
        <div className="flex items-center justify-between bg-slate-50 px-3 py-2 rounded-lg text-xs">
          <span className="text-slate-500">
            今日配额:<span className={`font-bold ml-1 ${quota.daily_quota_remaining === 0 ? 'text-red-500' : 'text-primary-600'}`}>{quota.daily_quota_remaining}</span><span className="text-slate-400">/{quota.daily_quota_total}</span>
          </span>
          <span className={`px-2 py-0.5 rounded-full text-xs ${quota.subscription_status === 'free' ? 'bg-slate-200 text-slate-600' : 'bg-amber-100 text-amber-700'}`}>
            {quota.subscription_status === 'free' ? '免费版' : '会员版'}
          </span>
        </div>
      )}

      {/* Error */}
      {error && <div className="bg-red-50 border border-red-200 text-red-600 text-sm px-3 py-2 rounded-lg">{error}</div>}

      {/* Actions */}
      <div className="flex items-center gap-3">
        <button
          onClick={handleSubmit}
          disabled={loading}
          className="flex-1 flex items-center justify-center gap-2 bg-primary-500 hover:bg-primary-600 disabled:bg-primary-300 text-white font-medium py-3 rounded-xl transition-all"
        >
          {loading ? <><Loader2 size={18} className="animate-spin" /> 正在生成...</> : <><Sparkles size={18} /> 生成小红书图文</>}
        </button>
        <button onClick={fillDemo} className="flex items-center gap-1 px-3 py-3 text-sm text-slate-500 hover:text-slate-700 hover:bg-slate-100 rounded-xl transition-all">
          <Wand2 size={16} /> 示例
        </button>
      </div>

      {/* Result */}
      {result && (
        <div className="space-y-4 animate-fade-in">
          {/* Titles */}
          <div className="bg-white rounded-xl border border-slate-200 overflow-hidden">
            <div className="px-4 py-3 border-b border-slate-100 bg-slate-50">
              <h3 className="text-sm font-medium text-slate-700">封面标题（3个版本）</h3>
            </div>
            <div className="divide-y divide-slate-100">
              {result.titles.map((t, i) => (
                <div key={i} className="px-4 py-3">
                  <div className="flex items-start justify-between gap-2">
                    <div className="flex-1">
                      <span className={`text-xs px-2 py-0.5 rounded-full ${i === 0 ? 'bg-red-50 text-red-600' : i === 1 ? 'bg-blue-50 text-blue-600' : 'bg-amber-50 text-amber-600'}`}>
                        {t.version} · {t.style}
                      </span>
                      <p className="mt-2 text-sm font-medium text-slate-800">{t.title}</p>
                      <p className="mt-1 text-xs text-slate-400">{t.hook_analysis}</p>
                    </div>
                    <button
                      onClick={() => copyText(t.title, `title-${i}`)}
                      className="p-1.5 text-slate-400 hover:text-slate-600 hover:bg-slate-100 rounded-lg transition-colors shrink-0"
                    >
                      {copied === `title-${i}` ? <Check size={14} className="text-green-500" /> : <Copy size={14} />}
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Content */}
          <div className="bg-white rounded-xl border border-slate-200 overflow-hidden">
            <div className="px-4 py-3 border-b border-slate-100 bg-slate-50 flex items-center justify-between">
              <h3 className="text-sm font-medium text-slate-700">正文内容</h3>
              <button
                onClick={() => copyText(result.content, 'content')}
                className="p-1.5 text-slate-400 hover:text-slate-600 hover:bg-slate-100 rounded-lg transition-colors"
              >
                {copied === 'content' ? <Check size={14} className="text-green-500" /> : <Copy size={14} />}
              </button>
            </div>
            <div className="px-4 py-4">
              <div className="script-content text-sm text-slate-700 whitespace-pre-wrap leading-relaxed">
                {result.content}
              </div>
            </div>
          </div>

          {/* Tags */}
          <div className="bg-white rounded-xl border border-slate-200 overflow-hidden">
            <div className="px-4 py-3 border-b border-slate-100 bg-slate-50 flex items-center gap-2">
              <Tag size={14} className="text-slate-400" />
              <h3 className="text-sm font-medium text-slate-700">标签推荐</h3>
            </div>
            <div className="px-4 py-3">
              <div className="flex flex-wrap gap-2">
                {result.tags.map((tag, i) => (
                  <span key={i} className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs ${getHeatColor(tag.heat)}`}>
                    #{tag.tag}
                    <span className="opacity-60">{tag.heat}</span>
                  </span>
                ))}
              </div>
            </div>
          </div>

          {/* Image Suggestions */}
          <div className="bg-white rounded-xl border border-slate-200 overflow-hidden">
            <div className="px-4 py-3 border-b border-slate-100 bg-slate-50 flex items-center gap-2">
              <Image size={14} className="text-slate-400" />
              <h3 className="text-sm font-medium text-slate-700">配图建议</h3>
            </div>
            <div className="divide-y divide-slate-100">
              {result.image_suggestions.map((img, i) => (
                <div key={i} className="px-4 py-3">
                  <p className="text-sm font-medium text-slate-700">图{i + 1} · {img.title}</p>
                  <p className="text-xs text-slate-500 mt-1">{img.description}</p>
                  <div className="mt-2 grid grid-cols-3 gap-2 text-xs">
                    <div className="bg-slate-50 px-2 py-1.5 rounded">
                      <span className="text-slate-400">构图</span>
                      <p className="text-slate-600">{img.composition}</p>
                    </div>
                    <div className="bg-slate-50 px-2 py-1.5 rounded">
                      <span className="text-slate-400">色调</span>
                      <p className="text-slate-600">{img.color_tone}</p>
                    </div>
                    <div className="bg-slate-50 px-2 py-1.5 rounded">
                      <span className="text-slate-400">排版</span>
                      <p className="text-slate-600">{img.text_layout}</p>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
