'use client';

import { useState, useEffect } from 'react';
import { Sparkles, Loader2, Wand2, User, LogOut } from 'lucide-react';
import ScriptResult from './ScriptResult';

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
const AUTH_TOKEN = 'demo_token_for_testing_only';

interface QuotaInfo {
  daily_quota_used: number;
  daily_quota_total: number;
  daily_quota_remaining: number;
  subscription_status: string;
}

interface Template {
  id: string;
  name: string;
  description: string;
  icon: string;
  example: string;
}

const TEMPLATES: Template[] = [
  {
    id: 'pain_reverse',
    name: '痛点反转型',
    description: '反向恐吓开头，激进促单',
    icon: '🔥',
    example: '千万别再用...',
  },
  {
    id: 'price_anchor',
    name: '价格锚定型',
    description: '原价对比，制造捡漏感',
    icon: '💰',
    example: '原价299，今天只要...',
  },
  {
    id: 'scene',
    name: '场景代入型',
    description: '描绘场景，温和种草',
    icon: '🎬',
    example: '想象一下，你刚下班...',
  },
  {
    id: 'trust',
    name: '信任背书型',
    description: '数据权威，建立信任',
    icon: '🏆',
    example: '卖了10万单，零差评...',
  },
];

const DURATIONS = [
  { value: '30s', label: '30秒' },
  { value: '60s', label: '60秒' },
  { value: '3min', label: '3分钟' },
];

const TONES = [
  { value: '亲切推荐', label: '亲切推荐' },
  { value: '紧迫促单', label: '紧迫促单' },
  { value: '专业权威', label: '专业权威' },
  { value: '轻松随意', label: '轻松随意' },
];

interface FormData {
  template_type: string;
  product_name: string;
  selling_points: string;
  target_audience: string;
  price: string;
  duration: string;
  tone: string;
}

const DEFAULT_FORM: FormData = {
  template_type: 'pain_reverse',
  product_name: '',
  selling_points: '',
  target_audience: '',
  price: '',
  duration: '60s',
  tone: '亲切推荐',
};

export default function ScriptGenerator() {
  const [form, setForm] = useState<FormData>(DEFAULT_FORM);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState<any>(null);
  const [quota, setQuota] = useState<QuotaInfo | null>(null);

  // Fetch quota on mount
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
    } catch {
      // Silently fail
    }
  };

  const handleChange = (field: keyof FormData, value: string) => {
    setForm((prev) => ({ ...prev, [field]: value }));
    setError('');
  };

  const handleSubmit = async () => {
    if (!form.product_name.trim()) {
      setError('请输入产品名称');
      return;
    }
    if (!form.selling_points.trim()) {
      setError('请输入核心卖点');
      return;
    }
    if (!form.target_audience.trim()) {
      setError('请输入目标人群');
      return;
    }

    setLoading(true);
    setError('');

    try {
      const res = await fetch(`${API_BASE}/scripts/generate`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'x-token': AUTH_TOKEN,
        },
        body: JSON.stringify({
          template_type: form.template_type,
          product_name: form.product_name,
          selling_points: form.selling_points,
          target_audience: form.target_audience,
          price: form.price || undefined,
          duration: form.duration,
          tone: form.tone,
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
      fetchQuota(); // Refresh quota after successful generation
    } catch (e: any) {
      setError(e.message || '网络错误，请检查后端服务是否运行');
    } finally {
      setLoading(false);
    }
  };

  const fillDemo = () => {
    setForm({
      template_type: 'pain_reverse',
      product_name: '便携式挂烫机',
      selling_points: '3秒出蒸汽，巴掌大小，不伤真丝衣物',
      target_audience: '租房党、出差族、精致宝妈',
      price: '79',
      duration: '60s',
      tone: '亲切推荐',
    });
  };

  return (
    <div className="space-y-6">
      {/* Template Selection */}
      <div>
        <label className="block text-sm font-medium text-slate-700 mb-2">
          选择模板风格
        </label>
        <div className="grid grid-cols-2 gap-3">
          {TEMPLATES.map((t) => (
            <button
              key={t.id}
              onClick={() => handleChange('template_type', t.id)}
              className={`p-3 rounded-xl border-2 text-left transition-all ${
                form.template_type === t.id
                  ? 'border-primary-500 bg-primary-50'
                  : 'border-slate-200 bg-white hover:border-slate-300'
              }`}
            >
              <div className="flex items-center gap-2 mb-1">
                <span className="text-lg">{t.icon}</span>
                <span
                  className={`text-sm font-medium ${
                    form.template_type === t.id
                      ? 'text-primary-700'
                      : 'text-slate-700'
                  }`}
                >
                  {t.name}
                </span>
              </div>
              <p className="text-xs text-slate-400">{t.description}</p>
            </button>
          ))}
        </div>
      </div>

      {/* Form Fields */}
      <div className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">
            产品名称 <span className="text-red-400">*</span>
          </label>
          <input
            type="text"
            value={form.product_name}
            onChange={(e) => handleChange('product_name', e.target.value)}
            placeholder="例如：便携式挂烫机"
            className="w-full px-3 py-2.5 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary-200 focus:border-primary-400 transition-all"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">
            核心卖点 <span className="text-red-400">*</span>
            <span className="text-xs text-slate-400 font-normal ml-1">（用逗号分隔）</span>
          </label>
          <textarea
            value={form.selling_points}
            onChange={(e) => handleChange('selling_points', e.target.value)}
            placeholder="例如：3秒出蒸汽，巴掌大小，不伤真丝衣物"
            rows={2}
            className="w-full px-3 py-2.5 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary-200 focus:border-primary-400 transition-all resize-none"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">
            目标人群 <span className="text-red-400">*</span>
          </label>
          <input
            type="text"
            value={form.target_audience}
            onChange={(e) => handleChange('target_audience', e.target.value)}
            placeholder="例如：租房党、出差族、精致宝妈"
            className="w-full px-3 py-2.5 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary-200 focus:border-primary-400 transition-all"
          />
        </div>

        <div className="grid grid-cols-2 gap-3">
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">
              产品价格 <span className="text-slate-400 font-normal">（可选）</span>
            </label>
            <div className="relative">
              <span className="absolute left-3 top-1/2 -translate-y-1/2 text-sm text-slate-400">
                ¥
              </span>
              <input
                type="text"
                value={form.price}
                onChange={(e) => handleChange('price', e.target.value)}
                placeholder="79"
                className="w-full pl-7 pr-3 py-2.5 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary-200 focus:border-primary-400 transition-all"
              />
            </div>
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">
              视频时长
            </label>
            <select
              value={form.duration}
              onChange={(e) => handleChange('duration', e.target.value)}
              className="w-full px-3 py-2.5 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary-200 focus:border-primary-400 transition-all bg-white"
            >
              {DURATIONS.map((d) => (
                <option key={d.value} value={d.value}>
                  {d.label}
                </option>
              ))}
            </select>
          </div>
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">
            语气风格
          </label>
          <div className="flex gap-2">
            {TONES.map((t) => (
              <button
                key={t.value}
                onClick={() => handleChange('tone', t.value)}
                className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-all ${
                  form.tone === t.value
                    ? 'bg-primary-500 text-white'
                    : 'bg-white border border-slate-200 text-slate-600 hover:border-slate-300'
                }`}
              >
                {t.label}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Quota Info */}
      {quota && (
        <div className="flex items-center justify-between bg-slate-50 px-3 py-2 rounded-lg text-xs">
          <span className="text-slate-500">
            今日配额:
            <span className={`font-bold ml-1 ${quota.daily_quota_remaining === 0 ? 'text-red-500' : 'text-primary-600'}`}>
              {quota.daily_quota_remaining}
            </span>
            <span className="text-slate-400">/{quota.daily_quota_total}</span>
          </span>
          <span className={`px-2 py-0.5 rounded-full text-xs ${
            quota.subscription_status === 'free'
              ? 'bg-slate-200 text-slate-600'
              : 'bg-amber-100 text-amber-700'
          }`}>
            {quota.subscription_status === 'free' ? '免费版' : '会员版'}
          </span>
        </div>
      )}

      {/* Error */}
      {error && (
        <div className="bg-red-50 border border-red-200 text-red-600 text-sm px-3 py-2 rounded-lg">
          {error}
        </div>
      )}

      {/* Actions */}
      <div className="flex items-center gap-3">
        <button
          onClick={handleSubmit}
          disabled={loading}
          className="flex-1 flex items-center justify-center gap-2 bg-primary-500 hover:bg-primary-600 disabled:bg-primary-300 text-white font-medium py-3 rounded-xl transition-all"
        >
          {loading ? (
            <>
              <Loader2 size={18} className="animate-spin" />
              正在生成...
            </>
          ) : (
            <>
              <Sparkles size={18} />
              生成脚本
            </>
          )}
        </button>
        <button
          onClick={fillDemo}
          className="flex items-center gap-1 px-3 py-3 text-sm text-slate-500 hover:text-slate-700 hover:bg-slate-100 rounded-xl transition-all"
        >
          <Wand2 size={16} />
          示例
        </button>
      </div>

      {/* Result */}
      {result && (
        <ScriptResult
          versions={result.versions}
          productName={result.product_name}
        />
      )}
    </div>
  );
}
