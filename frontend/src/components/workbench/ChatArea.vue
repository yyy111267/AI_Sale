<script setup lang="ts">
import { ref, onMounted, nextTick, watch } from 'vue';
import { CheckSquare, Download, ArrowRight, MoreHorizontal } from 'lucide-vue-next';

const props = defineProps<{
  messages: any[]
}>();

const chatContainer = ref<HTMLElement | null>(null);

const scrollToBottom = async () => {
  await nextTick();
  if (chatContainer.value) {
    chatContainer.value.scrollTop = chatContainer.value.scrollHeight;
  }
};

onMounted(() => {
  scrollToBottom();
});

// Watch for changes to scroll
watch(() => props.messages.length, scrollToBottom, { deep: true });
</script>

<template>
  <div 
    ref="chatContainer"
    class="flex-1 overflow-y-auto p-4 md:p-6 space-y-6 scroll-smooth"
  >
    <div v-for="msg in messages" :key="msg.id" class="flex w-full" :class="msg.type === 'user' ? 'justify-end' : 'justify-start'">
      
      <!-- Agent Avatar -->
      <div v-if="msg.type === 'agent'" class="w-8 h-8 rounded-full bg-gradient-to-br from-violet-400 to-violet-300 flex items-center justify-center text-white text-sm mr-3 shrink-0 shadow-sm">
        <span v-if="msg.agent === 'data'">🔍</span>
        <span v-else-if="msg.agent === 'sdr'">📊</span>
        <span v-else>💬</span>
      </div>

      <!-- Bubble -->
      <div 
        class="max-w-[85%] md:max-w-[75%] rounded-2xl p-4 shadow-sm relative group"
        :class="[
          msg.type === 'user' 
            ? 'bg-gradient-to-br from-brand-primary to-indigo-600 text-white rounded-br-sm' 
            : 'bg-white border border-gray-200 text-gray-900 rounded-bl-sm'
        ]"
      >
        <!-- Agent Header -->
        <div v-if="msg.type === 'agent'" class="flex items-center justify-between mb-2 pb-2 border-b border-gray-100">
          <span class="text-xs font-bold text-violet-600">
            {{ msg.agent === 'data' ? 'Data Agent' : msg.agent === 'sdr' ? 'SDR Agent' : 'Sales Agent' }}
          </span>
          <span class="text-[10px] text-gray-400">{{ msg.timestamp }}</span>
        </div>

        <!-- Content Types -->
        
        <!-- Intro Content -->
        <div v-if="msg.contentType === 'intro' && typeof msg.content === 'object' && 'title' in msg.content" class="space-y-4">
          <div class="space-y-1">
            <div class="text-sm font-semibold text-gray-900">{{ msg.content.title }}</div>
            <div class="text-sm text-gray-700">{{ msg.content.intro }}</div>
          </div>
          <div class="space-y-2">
            <div class="text-xs font-medium text-gray-500">核心能力</div>
            <ul class="text-sm text-gray-800 space-y-1 list-disc list-inside">
              <li v-for="(feature, idx) in msg.content.features" :key="idx">{{ feature }}</li>
            </ul>
          </div>
          <div class="space-y-2">
            <div class="text-xs font-medium text-gray-500">现在想做什么？</div>
            <div class="flex flex-wrap gap-2">
              <button
                v-for="(opt, idx) in msg.content.options"
                :key="idx"
                class="px-3 py-1.5 bg-brand-primary text-white rounded-full text-xs font-medium hover:shadow-md shadow-brand-primary/20 transition"
              >
                {{ opt }}
              </button>
            </div>
          </div>
          <div class="space-y-2">
            <div class="text-xs font-medium text-gray-500">快捷指令</div>
            <div class="flex flex-wrap gap-2">
              <span
                v-for="(cmd, idx) in msg.content.shortcuts"
                :key="idx"
                class="px-2 py-1 bg-gray-100 text-gray-700 rounded-full text-[11px] border border-gray-200"
              >
                {{ cmd }}
              </span>
            </div>
          </div>
        </div>

        <!-- Text Content -->
        <div v-else-if="msg.contentType === 'text'" class="text-sm leading-relaxed whitespace-pre-wrap">
          {{ msg.content }}
        </div>

        <!-- Progress Content -->
        <div v-else-if="msg.contentType === 'progress' && typeof msg.content === 'object' && 'progress' in msg.content" class="space-y-3">
          <div class="text-sm">{{ msg.content.text }}</div>
          <div class="bg-gray-50 rounded-lg p-3 space-y-3 text-xs">
            <div v-for="(step, idx) in msg.content.progress" :key="idx">
              <div class="flex items-center gap-2 mb-1">
                <span v-if="step.status === 'completed'" class="text-emerald-500">✓</span>
                <span v-else class="text-amber-500 animate-pulse">⚡</span>
                <span class="font-medium text-gray-700">{{ step.label }}</span>
              </div>
              <ul class="pl-6 space-y-1 text-gray-500">
                <li v-for="(detail, dIdx) in step.details" :key="dIdx" class="list-disc list-inside">
                  {{ detail }}
                </li>
              </ul>
            </div>
          </div>
        </div>

        <!-- Structured Content (Table/Cards) -->
        <div v-else-if="msg.contentType === 'structured' && typeof msg.content === 'object' && 'leads' in msg.content" class="space-y-3">
          <div class="text-sm font-medium text-gray-900 bg-blue-50 text-blue-700 px-3 py-2 rounded-lg inline-block">
            {{ msg.content.summary }}
          </div>
          
          <!-- Desktop Table -->
          <div class="hidden md:block border border-gray-200 rounded-lg overflow-hidden">
            <table class="w-full text-left text-xs">
              <thead class="bg-gray-50 text-gray-500 font-medium">
                <tr>
                  <th class="p-3 w-8"><input type="checkbox" class="rounded border-gray-300" /></th>
                  <th class="p-3">公司名称</th>
                  <th class="p-3">规模/营收</th>
                  <th class="p-3">信号</th>
                  <th class="p-3">评分</th>
                  <th class="p-3">操作</th>
                </tr>
              </thead>
              <tbody class="divide-y divide-gray-100 bg-white">
                <tr v-for="lead in msg.content.leads" :key="lead.id" class="hover:bg-gray-50 transition-colors">
                  <td class="p-3"><input type="checkbox" class="rounded border-gray-300" /></td>
                  <td class="p-3 font-medium text-gray-900">{{ lead.name }}</td>
                  <td class="p-3 text-gray-500">{{ lead.scale }} / {{ lead.revenue }}</td>
                  <td class="p-3">
                    <div class="flex gap-1 flex-wrap">
                      <span v-for="s in lead.signals" :key="s" class="px-1.5 py-0.5 bg-blue-50 text-blue-600 rounded text-[10px]">{{ s }}</span>
                    </div>
                  </td>
                  <td class="p-3">
                    <div class="flex flex-col">
                      <span class="font-bold text-emerald-600">{{ lead.score }}分</span>
                      <span class="text-[10px] text-gray-400">置信度 {{ lead.confidence }}%</span>
                    </div>
                  </td>
                  <td class="p-3">
                    <button class="text-brand-primary hover:underline">详情</button>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>

          <!-- Mobile Cards -->
          <div class="md:hidden space-y-2">
            <div v-for="lead in msg.content.leads" :key="lead.id" class="border border-gray-200 rounded-lg p-3 bg-white">
              <div class="flex justify-between items-start mb-2">
                <div class="font-medium text-sm">{{ lead.name }}</div>
                <span class="bg-emerald-100 text-emerald-700 px-1.5 py-0.5 rounded text-xs font-bold">{{ lead.score }}分</span>
              </div>
              <div class="text-xs text-gray-500 space-y-1 mb-3">
                <div class="flex justify-between">
                  <span>规模: {{ lead.scale }}</span>
                  <span>营收: {{ lead.revenue }}</span>
                </div>
                <div class="flex gap-1 flex-wrap mt-1">
                   <span v-for="s in lead.signals" :key="s" class="px-1.5 py-0.5 bg-blue-50 text-blue-600 rounded text-[10px]">{{ s }}</span>
                </div>
              </div>
              <button class="w-full py-1.5 border border-gray-200 rounded text-xs text-gray-600 font-medium hover:bg-gray-50">查看详情</button>
            </div>
          </div>

          <div class="flex gap-3 pt-2">
            <button class="flex-1 py-2 px-3 bg-white border border-gray-200 text-gray-600 rounded-lg text-xs font-medium flex items-center justify-center gap-2 hover:border-brand-primary hover:text-brand-primary transition-colors">
              <Download class="w-3.5 h-3.5" /> 导出Excel
            </button>
            <button class="flex-1 py-2 px-3 bg-brand-primary text-white rounded-lg text-xs font-medium flex items-center justify-center gap-2 hover:shadow-lg shadow-brand-primary/30 transition-all">
              <ArrowRight class="w-3.5 h-3.5" /> 推进到 SDR
            </button>
          </div>
        </div>

        <!-- Typing Indicator -->
        <div v-else-if="msg.contentType === 'typing'" class="flex items-center gap-3">
          <div class="flex space-x-1">
            <div class="w-2 h-2 bg-brand-primary rounded-full animate-bounce [animation-delay:-0.3s]"></div>
            <div class="w-2 h-2 bg-brand-primary rounded-full animate-bounce [animation-delay:-0.15s]"></div>
            <div class="w-2 h-2 bg-brand-primary rounded-full animate-bounce"></div>
          </div>
          <span class="text-xs text-gray-500">{{ msg.content }}</span>
        </div>
        
        <!-- User Timestamp (if not agent header) -->
        <div v-if="msg.type === 'user'" class="text-[10px] text-white/70 text-right mt-1">
          {{ msg.timestamp }}
        </div>

        <!-- Hover Actions -->
        <div class="absolute top-2 right-2 opacity-0 group-hover:opacity-100 transition-opacity" v-if="msg.type === 'agent'">
          <button class="p-1 text-gray-400 hover:text-gray-600 bg-white rounded shadow-sm">
             <MoreHorizontal class="w-4 h-4" />
          </button>
        </div>
      </div>
    </div>
  </div>
</template>
