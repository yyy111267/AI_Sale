<script setup lang="ts">
import { computed } from 'vue';
import { 
  X, 
  List, 
  Eye, 
  Zap, 
  ArrowRight, 
  FileText, 
  Save, 
  PieChart, 
  AlertTriangle, 
  Bell, 
  Mail, 
  Archive, 
  Target
} from 'lucide-vue-next';
import { contextData } from '@/mocks/data';

const props = defineProps<{
  agentId: string;
  isOpen?: boolean;
}>();

const emit = defineEmits(['close']);

const isDataAgent = computed(() => props.agentId === 'data');
const isSDRAgent = computed(() => props.agentId === 'sdr');
const isSalesAgent = computed(() => props.agentId === 'sales');
</script>

<template>
  <aside 
    class="right-panel fixed right-0 top-[60px] bottom-0 w-full md:w-[360px] bg-white border-l border-gray-200 z-30 transition-transform duration-300 flex flex-col"
    :class="isOpen ? 'translate-x-0' : 'translate-x-full'"
  >
    <!-- Header -->
    <div class="h-[60px] px-5 flex items-center justify-between border-b border-gray-200 shrink-0">
      <h3 class="font-semibold text-gray-900">
        当前上下文: 
        <span v-if="isDataAgent">Data Agent</span>
        <span v-else-if="isSDRAgent">SDR Agent</span>
        <span v-else-if="isSalesAgent">Sales Agent</span>
      </h3>
      <button 
        class="p-2 text-gray-400 hover:text-gray-900 hover:bg-gray-100 rounded-lg transition-colors"
        @click="emit('close')"
      >
        <X class="w-5 h-5" />
      </button>
    </div>

    <!-- Body -->
    <div class="flex-1 overflow-y-auto p-5">
      
      <!-- DATA AGENT CONTEXT -->
      <div v-if="isDataAgent" class="space-y-6">
        <div class="context-section">
          <div class="flex items-center gap-2 text-sm font-semibold text-gray-900 mb-3">
            <List class="w-4 h-4 text-brand-primary" />
            <span>已挖掘线索 ({{ contextData.data.leads.length }}条)</span>
          </div>
          
          <div class="space-y-2">
            <div 
              v-for="lead in contextData.data.leads" 
              :key="lead.id"
              class="flex items-start gap-3 p-3 rounded-lg border border-gray-200 transition-all hover:shadow-sm hover:border-brand-primary bg-gray-50 hover:bg-white"
              :class="{ 'border-brand-primary bg-blue-50/50': lead.selected }"
            >
              <input type="checkbox" :checked="lead.selected" class="mt-1 rounded border-gray-300 text-brand-primary focus:ring-brand-primary" />
              <div class="flex-1 min-w-0">
                <div class="font-medium text-sm text-gray-900">{{ lead.name }}</div>
                <div class="flex items-center gap-2 text-xs text-gray-500 mt-1">
                  <span class="font-medium">ICP: {{ lead.icp }}分</span>
                  <span class="text-gray-300">|</span>
                  <span class="font-medium">置信度: {{ lead.confidence }}%</span>
                </div>
              </div>
              <button class="p-1.5 text-gray-400 hover:text-brand-primary hover:bg-gray-100 rounded-md">
                <Eye class="w-4 h-4" />
              </button>
            </div>
            
            <div class="text-center py-2 text-xs text-gray-500 flex items-center justify-center gap-1 cursor-pointer hover:text-brand-primary">
              <span>+ 2条线索已折叠</span>
              <span class="underline">展开全部</span>
            </div>
          </div>
        </div>

        <div class="context-section">
          <div class="flex items-center gap-2 text-sm font-semibold text-gray-900 mb-3">
            <Zap class="w-4 h-4 text-brand-primary" />
            <span>快捷操作</span>
          </div>
          <div class="space-y-2">
            <button class="w-full flex items-center justify-center gap-2 py-2.5 px-4 bg-gradient-to-r from-brand-primary to-indigo-600 text-white rounded-lg text-sm font-medium hover:shadow-lg hover:shadow-brand-primary/30 transition-all">
              <ArrowRight class="w-4 h-4" />
              全选并推进到 SDR
            </button>
            <button class="w-full flex items-center justify-center gap-2 py-2.5 px-4 bg-white border border-gray-200 text-gray-600 rounded-lg text-sm font-medium hover:border-brand-primary hover:text-brand-primary hover:bg-gray-50 transition-all">
              <FileText class="w-4 h-4" />
              生成线索报告
            </button>
            <button class="w-full flex items-center justify-center gap-2 py-2.5 px-4 bg-white border border-gray-200 text-gray-600 rounded-lg text-sm font-medium hover:border-brand-primary hover:text-brand-primary hover:bg-gray-50 transition-all">
              <Save class="w-4 h-4" />
              保存为线索池
            </button>
          </div>
        </div>
      </div>

      <!-- SDR AGENT CONTEXT -->
      <div v-if="isSDRAgent" class="space-y-6">
        <div class="context-section">
          <div class="flex items-center gap-2 text-sm font-semibold text-gray-900 mb-3">
            <PieChart class="w-4 h-4 text-brand-primary" />
            <span>评分分布</span>
          </div>
          
          <div class="bg-gray-50 rounded-xl p-4 flex items-center justify-between">
             <!-- Simplified Chart Representation -->
            <div class="relative w-24 h-24 mx-auto">
              <svg viewBox="0 0 100 100" class="w-full h-full transform -rotate-90">
                <circle cx="50" cy="50" r="40" fill="none" stroke="#ef4444" stroke-width="12" stroke-dasharray="251.2" stroke-dashoffset="0" />
                <circle cx="50" cy="50" r="40" fill="none" stroke="#f59e0b" stroke-width="12" stroke-dasharray="251.2" stroke-dashoffset="70" />
                <circle cx="50" cy="50" r="40" fill="none" stroke="#10b981" stroke-width="12" stroke-dasharray="251.2" stroke-dashoffset="145" />
              </svg>
            </div>
            
            <div class="space-y-2 text-xs">
              <div class="flex items-center gap-2">
                <span class="w-2 h-2 rounded-full bg-emerald-500"></span>
                <span class="text-gray-600">高意向 (43%)</span>
              </div>
              <div class="flex items-center gap-2">
                <span class="w-2 h-2 rounded-full bg-amber-500"></span>
                <span class="text-gray-600">潜在 (29%)</span>
              </div>
              <div class="flex items-center gap-2">
                <span class="w-2 h-2 rounded-full bg-red-500"></span>
                <span class="text-gray-600">低价值 (28%)</span>
              </div>
            </div>
          </div>
        </div>

        <div class="context-section">
          <div class="flex items-center gap-2 text-sm font-semibold text-red-600 mb-3">
            <AlertTriangle class="w-4 h-4" />
            <span>异常信号提醒 ({{ contextData.sdr.anomalies.length }}条)</span>
          </div>
          
          <div class="space-y-2">
            <div 
              v-for="(anomaly, idx) in contextData.sdr.anomalies" 
              :key="idx"
              class="flex gap-3 p-3 rounded-lg border transition-all"
              :class="anomaly.type === 'warning' ? 'bg-amber-50 border-amber-200' : 'bg-blue-50 border-blue-200'"
            >
              <div class="text-lg shrink-0">{{ anomaly.type === 'warning' ? '⚠️' : '🔔' }}</div>
              <div>
                <div class="font-medium text-sm text-gray-900">{{ anomaly.name }}</div>
                <div class="text-xs text-gray-600 mt-0.5">{{ anomaly.desc }}</div>
              </div>
            </div>
          </div>
        </div>

        <div class="context-section">
          <div class="flex items-center gap-2 text-sm font-semibold text-gray-900 mb-3">
            <Zap class="w-4 h-4 text-brand-primary" />
            <span>快捷操作</span>
          </div>
          <div class="space-y-2">
            <button class="w-full flex items-center justify-center gap-2 py-2.5 px-4 bg-gradient-to-r from-brand-primary to-indigo-600 text-white rounded-lg text-sm font-medium hover:shadow-lg hover:shadow-brand-primary/30 transition-all">
              <ArrowRight class="w-4 h-4" />
              推进高意向线索到 Sales
            </button>
            <button class="w-full flex items-center justify-center gap-2 py-2.5 px-4 bg-white border border-gray-200 text-gray-600 rounded-lg text-sm font-medium hover:border-brand-primary hover:text-brand-primary hover:bg-gray-50 transition-all">
              <Mail class="w-4 h-4" />
              发送培育邮件给 MQL
            </button>
            <button class="w-full flex items-center justify-center gap-2 py-2.5 px-4 bg-white border border-gray-200 text-gray-600 rounded-lg text-sm font-medium hover:border-brand-primary hover:text-brand-primary hover:bg-gray-50 transition-all">
              <Archive class="w-4 h-4" />
              低价值线索归档
            </button>
          </div>
        </div>
      </div>

      <!-- SALES AGENT CONTEXT -->
      <div v-if="isSalesAgent" class="space-y-6">
        <div class="context-section">
          <div class="flex items-center gap-2 text-sm font-semibold text-gray-900 mb-3">
            <FileText class="w-4 h-4 text-brand-primary" />
            <span>会议纪要 (最新)</span>
          </div>
          
          <div class="bg-white border border-gray-200 rounded-xl p-4 shadow-sm">
            <div class="flex justify-between items-start mb-3 pb-3 border-b border-gray-100">
              <div class="text-sm font-medium text-gray-900">{{ contextData.sales.meeting.customer }}</div>
              <div class="text-xs text-gray-500">{{ contextData.sales.meeting.date }}</div>
            </div>
            
            <div class="space-y-2 mb-3">
              <div v-for="(highlight, idx) in contextData.sales.meeting.highlights" :key="idx" class="flex text-xs">
                <span class="text-gray-500 w-12 shrink-0">{{ highlight.label }}:</span>
                <span class="text-gray-900 font-medium">{{ highlight.value }}</span>
              </div>
            </div>
            
            <button class="text-xs text-brand-primary hover:underline font-medium flex items-center gap-1">
              查看完整纪要 <ArrowRight class="w-3 h-3" />
            </button>
          </div>
        </div>

        <div class="context-section">
          <div class="flex items-center gap-2 text-sm font-semibold text-gray-900 mb-3">
            <Target class="w-4 h-4 text-brand-primary" />
            <span>赢单率预测</span>
          </div>
          
          <div class="flex flex-col gap-4">
             <div class="relative w-32 h-32 mx-auto">
              <svg viewBox="0 0 100 100" class="w-full h-full transform -rotate-90">
                <circle cx="50" cy="50" r="45" fill="none" stroke="#e5e7eb" stroke-width="8" />
                <circle cx="50" cy="50" r="45" fill="none" stroke="url(#gradient)" stroke-width="8" stroke-dasharray="282.7" :stroke-dashoffset="282.7 * (1 - 0.65)" stroke-linecap="round" />
                <defs>
                  <linearGradient id="gradient" x1="0%" y1="0%" x2="100%" y2="0%">
                    <stop offset="0%" stop-color="#3370ff" />
                    <stop offset="100%" stop-color="#10b981" />
                  </linearGradient>
                </defs>
              </svg>
              <div class="absolute inset-0 flex flex-col items-center justify-center">
                <span class="text-2xl font-bold text-gray-900">{{ contextData.sales.winRate }}%</span>
                <span class="text-[10px] text-gray-500 uppercase tracking-wide">赢单概率</span>
              </div>
            </div>
            
            <div class="space-y-3 text-xs">
              <div class="bg-emerald-50 border border-emerald-100 rounded-lg p-2.5">
                 <div class="font-semibold text-emerald-800 mb-1">✅ 正向因素:</div>
                 <ul class="list-disc pl-4 text-emerald-700 space-y-0.5">
                   <li v-for="f in contextData.sales.factors.positive" :key="f">{{ f }}</li>
                 </ul>
              </div>
              <div class="bg-amber-50 border border-amber-100 rounded-lg p-2.5">
                 <div class="font-semibold text-amber-800 mb-1">⚠️ 风险因素:</div>
                 <ul class="list-disc pl-4 text-amber-700 space-y-0.5">
                   <li v-for="f in contextData.sales.factors.risk" :key="f">{{ f }}</li>
                 </ul>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </aside>
</template>
