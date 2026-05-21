'use client';

import { useState } from 'react';
import { Video, BookOpen } from 'lucide-react';
import ScriptGenerator from '@/components/ScriptGenerator';
import XiaohongshuGenerator from '@/components/XiaohongshuGenerator';

type Tab = 'script' | 'xiaohongshu';

export default function Home() {
  const [activeTab, setActiveTab] = useState<Tab>('script');

  const tabs = [
    { id: 'script' as Tab, label: '短视频脚本', icon: Video },
    { id: 'xiaohongshu' as Tab, label: '小红书图文', icon: BookOpen },
  ];

  return (
    <main className="min-h-screen bg-slate-50">
      {/* Header */}
      <header className="bg-white border-b border-slate-200 sticky top-0 z-10">
        <div className="max-w-3xl mx-auto px-4 py-3 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 bg-primary-500 rounded-lg flex items-center justify-center">
              <span className="text-white font-bold text-sm">AI</span>
            </div>
            <h1 className="font-bold text-slate-800">内容生成器</h1>
          </div>
          <div className="text-xs text-slate-500">
            Phase 1-2 MVP
          </div>
        </div>
      </header>

      {/* Hero */}
      <div className="bg-white border-b border-slate-200">
        <div className="max-w-3xl mx-auto px-4 py-6 text-center">
          <h2 className="text-2xl font-bold text-slate-800 mb-2">
            {activeTab === 'script' ? '30秒写出爆款带货口播稿' : '一键生成小红书爆款图文'}
          </h2>
          <p className="text-slate-500 text-sm">
            {activeTab === 'script'
              ? '输入产品信息，AI 生成3种风格的带货脚本，含语气标注和拍摄建议'
              : '输入产品信息，AI 生成封面标题+正文+标签+配图建议'}
          </p>
        </div>

        {/* Tab Navigation */}
        <div className="max-w-3xl mx-auto px-4 pb-4">
          <div className="flex gap-1 bg-slate-100 p-1 rounded-xl">
            {tabs.map((tab) => {
              const Icon = tab.icon;
              return (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`flex-1 flex items-center justify-center gap-2 py-2.5 rounded-lg text-sm font-medium transition-all ${
                    activeTab === tab.id
                      ? 'bg-white text-primary-600 shadow-sm'
                      : 'text-slate-500 hover:text-slate-700'
                  }`}
                >
                  <Icon size={16} />
                  {tab.label}
                </button>
              );
            })}
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-3xl mx-auto px-4 py-6">
        {activeTab === 'script' ? <ScriptGenerator /> : <XiaohongshuGenerator />}
      </div>

      {/* Footer */}
      <footer className="border-t border-slate-200 bg-white mt-12">
        <div className="max-w-3xl mx-auto px-4 py-6 text-center text-xs text-slate-400">
          AI Script Generator · Phase 1-2 MVP
        </div>
      </footer>
    </main>
  );
}
