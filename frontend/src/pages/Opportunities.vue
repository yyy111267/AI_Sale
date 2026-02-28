<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { 
  Sparkles, 
  MessageSquare, 
  Phone, 
  Mail, 
  Calendar, 
  ArrowRight,
  Target,
  TrendingUp,
  Clock
} from 'lucide-vue-next';
import { getCustomers, updateCustomer, type Customer } from '@/api/customers';
import { getSalesSuggestion } from '@/api/agents';

const router = useRouter();

// 状态管理
const loading = ref(false);
const opportunities = ref<Customer[]>([]);
const suggestingId = ref<number | null>(null);

// 加载商机列表
const loadOpportunities = async () => {
  loading.value = true;
  try {
    const customers = await getCustomers({
      status: 'Opportunity',
      limit: 100
    });
    opportunities.value = customers;
  } catch (error) {
    console.error('加载商机失败:', error);
    alert('加载商机失败');
  } finally {
    loading.value = false;
  }
};

// 获取 AI 建议
const handleGetSuggestion = async (opp: Customer) => {
  suggestingId.value = opp.id;
  try {
    const result = await getSalesSuggestion({
      customer_id: opp.id,
      conversation_content: '客户正在考虑我们的产品',
      context: {
        stage: opp.current_stage,
        ai_score: opp.ai_score
      }
    });
    
    alert(`AI 建议：\n${result.suggested_response}\n\n预测赢单率：${result.win_rate}%\n情绪：${result.sentiment}`);
  } catch (error) {
    console.error('获取建议失败:', error);
    alert('获取建议失败');
  } finally {
    suggestingId.value = null;
  }
};

// 更新阶段
const handleUpdateStage = async (opp: Customer, newStage: string) => {
  try {
    await updateCustomer(opp.id, {
      current_stage: newStage
    });
    alert('阶段更新成功');
    await loadOpportunities();
  } catch (error) {
    console.error('更新阶段失败:', error);
    alert('更新阶段失败');
  }
};

// 跳转详情
const goToDetail = (id: number) => {
  router.push(`/leads/${id}`);
};

// 获取阶段颜色
const getStageColor = (stage: string) => {
  const stageMap: Record<string, string> = {
    'O1': 'bg-blue-100 text-blue-700',
    'O2': 'bg-purple-100 text-purple-700',
    'O3': 'bg-emerald-100 text-emerald-700',
    'Win': 'bg-green-100 text-green-700',
    'Lost': 'bg-red-100 text-red-700'
  };
  return stageMap[stage] || 'bg-stone-100 text-stone-700';
};

// 格式化时间
const formatTime = (dateStr?: string) => {
  if (!dateStr) return '未知';
  const date = new Date(dateStr);
  const now = new Date();
  const diff = now.getTime() - date.getTime();
  const hours = Math.floor(diff / 3600000);
  const days = Math.floor(hours / 24);
  
  if (days > 0) return `${days}天前`;
  if (hours > 0) return `${hours}小时前`;
  return '刚刚';
};

// 页面加载
onMounted(() => {
  loadOpportunities();
});
</script>

<template>
  <div class="flex flex-col h-full gap-6">
    <!-- Header -->
    <div class="flex items-end justify-between px-1">
      <div>
        <h1 class="font-heading text-2xl font-bold text-stone-900">商机推进</h1>
        <p class="text-sm text-stone-500 mt-1">Sales Agent 实时辅助与话术推荐</p>
      </div>
      <div class="flex gap-3">
        <button class="flex items-center gap-2 px-4 py-2 bg-brand-primary text-white rounded-lg text-sm font-medium hover:bg-brand-primary-light shadow-sm shadow-brand-primary/20 transition-all hover:-translate-y-0.5">
          <TrendingUp class="w-4 h-4" />
          销售报表
        </button>
      </div>
    </div>

    <!-- Loading State -->
    <div v-if="loading" class="flex-1 flex items-center justify-center">
      <div class="text-stone-500">加载中...</div>
    </div>

    <!-- Empty State -->
    <div v-else-if="opportunities.length === 0" class="flex-1 flex items-center justify-center">
      <div class="text-center text-stone-400">
        <p class="text-lg font-medium mb-2">暂无商机数据</p>
        <p class="text-sm">当前没有处于商机阶段的客户</p>
      </div>
    </div>

    <!-- Opportunities Grid -->
    <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 overflow-y-auto">
      <div 
        v-for="opp in opportunities" 
        :key="opp.id"
        class="bg-white rounded-xl border border-stone-200 shadow-sm hover:shadow-md transition-all p-6 flex flex-col gap-4"
      >
        <!-- Header -->
        <div class="flex items-start justify-between">
          <div class="flex-1">
            <h3 
              @click="goToDetail(opp.id)"
              class="font-semibold text-lg text-stone-900 hover:text-brand-primary cursor-pointer transition-colors"
            >
              {{ opp.name }}
            </h3>
            <p class="text-sm text-stone-500 mt-1">{{ opp.industry || '未知行业' }}</p>
          </div>
          <span 
            class="px-2 py-1 rounded text-xs font-medium"
            :class="getStageColor(opp.current_stage || 'O1')"
          >
            {{ opp.current_stage || 'O1' }}
          </span>
        </div>

        <!-- Score & Win Rate -->
        <div class="flex items-center gap-4">
          <div class="flex-1">
            <div class="flex items-center justify-between mb-1">
              <span class="text-xs text-stone-500">AI 评分</span>
              <span class="text-sm font-bold text-stone-900">{{ opp.ai_score || 0 }}</span>
            </div>
            <div class="w-full h-1.5 bg-stone-100 rounded-full overflow-hidden">
              <div 
                class="h-full bg-gradient-to-r from-emerald-500 to-teal-500 rounded-full"
                :style="{ width: `${opp.ai_score || 0}%` }"
              ></div>
            </div>
          </div>
          <div class="flex-1">
            <div class="flex items-center justify-between mb-1">
              <span class="text-xs text-stone-500">赢单率</span>
              <span class="text-sm font-bold text-stone-900">{{ Math.round((opp.win_rate || 0) * 100) }}%</span>
            </div>
            <div class="w-full h-1.5 bg-stone-100 rounded-full overflow-hidden">
              <div 
                class="h-full bg-gradient-to-r from-indigo-500 to-purple-500 rounded-full"
                :style="{ width: `${(opp.win_rate || 0) * 100}%` }"
              ></div>
            </div>
          </div>
        </div>

        <!-- Info -->
        <div class="space-y-2 text-sm">
          <div class="flex items-center gap-2 text-stone-600">
            <TrendingUp class="w-4 h-4" />
            <span>规模：{{ opp.size || '未知' }}</span>
          </div>
          <div class="flex items-center gap-2 text-stone-600">
            <Clock class="w-4 h-4" />
            <span>最后更新：{{ formatTime(opp.updated_at) }}</span>
          </div>
          <div v-if="opp.expected_revenue" class="flex items-center gap-2 text-stone-600">
            <span>💰</span>
            <span>预期金额：¥{{ opp.expected_revenue?.toLocaleString() }}</span>
          </div>
        </div>

        <!-- Actions -->
        <div class="flex gap-2 pt-2 border-t border-stone-100">
          <button 
            @click="handleGetSuggestion(opp)"
            :disabled="suggestingId === opp.id"
            class="flex-1 flex items-center justify-center gap-2 px-3 py-2 bg-gradient-to-r from-indigo-500 to-purple-600 text-white rounded-lg text-sm font-medium hover:from-indigo-600 hover:to-purple-700 transition-all disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <Sparkles class="w-4 h-4" />
            {{ suggestingId === opp.id ? '分析中...' : 'AI 建议' }}
          </button>
          <button 
            @click="goToDetail(opp.id)"
            class="px-3 py-2 bg-white border border-stone-200 rounded-lg text-sm font-medium text-stone-600 hover:bg-stone-50 hover:text-stone-900 transition-all"
          >
            详情
          </button>
        </div>

        <!-- Quick Stage Update -->
        <div class="flex gap-1">
          <button 
            v-for="stage in ['O1', 'O2', 'O3', 'Win']" 
            :key="stage"
            @click="handleUpdateStage(opp, stage)"
            class="flex-1 px-2 py-1 text-xs rounded"
            :class="opp.current_stage === stage ? getStageColor(stage) : 'bg-stone-50 text-stone-600 hover:bg-stone-100'"
          >
            {{ stage }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>
