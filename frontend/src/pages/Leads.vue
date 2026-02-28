<script setup lang="ts">
import { ref, computed, onMounted } from 'vue';
import { 
  ArrowUpRight, 
  MoreHorizontal, 
  Search, 
  Filter, 
  Download,
  Flame,
  FileText,
  Megaphone,
  AlertTriangle,
  Eye,
  Clock,
  Sparkles,
  Target
} from 'lucide-vue-next';
import { useRouter } from 'vue-router';
import { getCustomers, type Customer } from '@/api/customers';
import { mineLeads, scoreCustomer } from '@/api/agents';

const router = useRouter();

// 状态管理
const leadsData = ref<Customer[]>([]);
const loading = ref(false);
const searchKeyword = ref('');
const isMining = ref(false);
const scoringIds = ref<Set<number>>(new Set());

// 加载客户列表
const loadLeads = async () => {
  loading.value = true;
  try {
    const customers = await getCustomers({
      status: 'New Lead',
      limit: 100
    });
    leadsData.value = customers;
  } catch (error) {
    console.error('加载线索失败:', error);
    alert('加载线索失败');
  } finally {
    loading.value = false;
  }
};

// AI 挖掘线索
const handleMineLeads = async () => {
  const keyword = prompt('请输入搜索关键词（例如：K12教育、在线教育）：');
  if (!keyword) return;

  isMining.value = true;
  try {
    const result = await mineLeads({
      query: keyword,
      filters: {}
    });
    
    alert(`成功挖掘 ${result.count} 条线索！`);
    // 重新加载列表
    await loadLeads();
  } catch (error) {
    console.error('挖掘失败:', error);
    alert('挖掘失败');
  } finally {
    isMining.value = false;
  }
};

// AI 评分
const handleScore = async (customerId: number) => {
  if (scoringIds.value.has(customerId)) return;
  
  scoringIds.value.add(customerId);
  try {
    const result = await scoreCustomer(customerId);
    alert(`AI评分完成！\n评分：${result.ai_score}\n建议：${result.recommendation}\n${result.summary}`);
    // 重新加载列表以更新分数
    await loadLeads();
  } catch (error) {
    console.error('评分失败:', error);
    alert('评分失败');
  } finally {
    scoringIds.value.delete(customerId);
  }
};

// 跳转详情
const goToDetail = (id: number) => {
  router.push(`/leads/${id}`);
};

// 排序后的线索
const sortedLeads = computed(() => {
  return [...leadsData.value].sort((a, b) => (b.ai_score || 0) - (a.ai_score || 0));
});

// 获取分数颜色
const getScoreColor = (score: number) => {
  if (score >= 80) return 'bg-emerald-500';
  if (score >= 60) return 'bg-amber-500';
  return 'bg-stone-300';
};

const getScoreTextColor = (score: number) => {
  if (score >= 80) return 'text-emerald-700';
  if (score >= 60) return 'text-amber-700';
  return 'text-stone-500';
};

// 格式化时间
const formatTime = (dateStr?: string) => {
  if (!dateStr) return '未知';
  const date = new Date(dateStr);
  const now = new Date();
  const diff = now.getTime() - date.getTime();
  const minutes = Math.floor(diff / 60000);
  const hours = Math.floor(minutes / 60);
  const days = Math.floor(hours / 24);
  
  if (days > 0) return `${days}天前`;
  if (hours > 0) return `${hours}小时前`;
  if (minutes > 0) return `${minutes}分钟前`;
  return '刚刚';
};

// 页面加载时获取数据
onMounted(() => {
  loadLeads();
});
</script>

<template>
  <div class="flex flex-col h-full gap-6">
    <!-- Header Section -->
    <div class="flex items-end justify-between px-1">
      <div>
        <h1 class="font-heading text-2xl font-bold text-stone-900">线索管理</h1>
        <p class="text-sm text-stone-500 mt-1">SDR Agent 实时评分与异常信号监测</p>
      </div>
      <div class="flex gap-3">
        <button 
          @click="handleMineLeads"
          :disabled="isMining"
          class="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-purple-500 to-indigo-600 text-white rounded-lg text-sm font-medium hover:from-purple-600 hover:to-indigo-700 shadow-sm shadow-purple-500/20 transition-all hover:-translate-y-0.5 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <Sparkles class="w-4 h-4" />
          {{ isMining ? '挖掘中...' : 'AI 挖掘线索' }}
        </button>
        <div class="relative">
          <Search class="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-stone-400" />
          <input 
            v-model="searchKeyword"
            type="text" 
            placeholder="搜索公司或联系人..." 
            class="pl-9 pr-4 py-2 bg-white border border-stone-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-brand-primary/20 focus:border-brand-primary w-64 shadow-sm"
          >
        </div>
        <button class="flex items-center gap-2 px-4 py-2 bg-white border border-stone-200 rounded-lg text-sm font-medium text-stone-600 hover:bg-stone-50 hover:text-stone-900 shadow-sm transition-all">
          <Filter class="w-4 h-4" />
          筛选
        </button>
        <button class="flex items-center gap-2 px-4 py-2 bg-brand-primary text-white rounded-lg text-sm font-medium hover:bg-brand-primary-light shadow-sm shadow-brand-primary/20 transition-all hover:-translate-y-0.5">
          <Download class="w-4 h-4" />
          导出列表
        </button>
      </div>
    </div>

    <!-- Table Section -->
    <div class="bg-white rounded-xl border border-stone-200 shadow-sm overflow-hidden flex-1 flex flex-col min-h-0">
      <!-- Loading State -->
      <div v-if="loading" class="flex items-center justify-center h-64">
        <div class="text-stone-500">加载中...</div>
      </div>

      <!-- Empty State -->
      <div v-else-if="sortedLeads.length === 0" class="flex flex-col items-center justify-center h-64">
        <div class="text-stone-400 text-center">
          <p class="text-lg font-medium mb-2">暂无线索数据</p>
          <p class="text-sm">点击"AI 挖掘线索"开始挖掘潜在客户</p>
        </div>
      </div>

      <!-- Table Content -->
      <template v-else>
        <div class="overflow-x-auto flex-1">
          <table class="w-full min-w-[1000px]">
            <thead>
              <tr class="border-b border-stone-100 bg-stone-50/50">
                <th class="py-4 px-6 text-left w-[200px]">
                  <div class="flex items-center gap-2 text-xs font-semibold text-stone-500 uppercase tracking-wider">
                    AI 意向分
                    <ArrowUpRight class="w-3 h-3 text-brand-primary" />
                  </div>
                </th>
                <th class="py-4 px-6 text-left w-[280px]">
                  <div class="text-xs font-semibold text-stone-500 uppercase tracking-wider">客户信息</div>
                </th>
                <th class="py-4 px-6 text-left">
                  <div class="text-xs font-semibold text-stone-500 uppercase tracking-wider">公司规模</div>
                </th>
                <th class="py-4 px-6 text-left w-[180px]">
                  <div class="text-xs font-semibold text-stone-500 uppercase tracking-wider">融资阶段</div>
                </th>
                <th class="py-4 px-6 text-left w-[150px]">
                  <div class="text-xs font-semibold text-stone-500 uppercase tracking-wider">最后活跃</div>
                </th>
                <th class="py-4 px-6 text-right w-[150px]">
                  <div class="text-xs font-semibold text-stone-500 uppercase tracking-wider">操作</div>
                </th>
              </tr>
            </thead>
            <tbody class="divide-y divide-stone-100">
              <tr 
                v-for="lead in sortedLeads" 
                :key="lead.id" 
                class="group hover:bg-stone-50/80 transition-colors"
              >
                <!-- AI Score Column -->
                <td class="py-4 px-6">
                  <div class="flex flex-col gap-2">
                    <div class="flex items-baseline gap-1">
                      <span class="text-2xl font-bold font-heading" :class="getScoreTextColor(lead.ai_score || 0)">{{ lead.ai_score || 0 }}</span>
                      <span class="text-xs text-stone-400 font-medium">/ 100</span>
                    </div>
                    <div class="w-full h-1.5 bg-stone-100 rounded-full overflow-hidden">
                      <div 
                        class="h-full rounded-full transition-all duration-1000 ease-out"
                        :class="getScoreColor(lead.ai_score || 0)"
                        :style="{ width: `${lead.ai_score || 0}%` }"
                      ></div>
                    </div>
                  </div>
                </td>

                <!-- Company Info -->
                <td class="py-4 px-6">
                  <div @click="goToDetail(lead.id)" class="cursor-pointer">
                    <div class="font-semibold text-stone-900 text-base group-hover:text-brand-primary transition-colors">
                      {{ lead.name }}
                    </div>
                    <div class="text-xs text-stone-500 mt-1 flex items-center gap-2">
                      <span v-if="lead.industry" class="px-1.5 py-0.5 rounded bg-stone-100 text-stone-600 border border-stone-200">{{ lead.industry }}</span>
                      <span v-if="lead.website" class="text-stone-400">{{ lead.website }}</span>
                    </div>
                  </div>
                </td>

                <!-- Company Size -->
                <td class="py-4 px-6">
                  <div class="text-sm text-stone-700">{{ lead.size || '未知' }}</div>
                </td>

                <!-- Financing -->
                <td class="py-4 px-6">
                  <div class="text-sm text-stone-700">{{ lead.financing || '未知' }}</div>
                </td>

                <!-- Last Activity -->
                <td class="py-4 px-6">
                  <div class="text-sm text-stone-500">{{ formatTime(lead.updated_at || lead.created_at) }}</div>
                </td>

                <!-- Actions -->
                <td class="py-4 px-6 text-right">
                  <div class="flex items-center justify-end gap-2">
                    <button 
                      @click="handleScore(lead.id)"
                      :disabled="scoringIds.has(lead.id)"
                      class="flex items-center gap-1 px-2 py-1 text-xs bg-gradient-to-r from-blue-500 to-indigo-600 text-white rounded hover:from-blue-600 hover:to-indigo-700 transition-all disabled:opacity-50 disabled:cursor-not-allowed"
                    >
                      <Target class="w-3 h-3" />
                      {{ scoringIds.has(lead.id) ? '评分中...' : 'AI评分' }}
                    </button>
                    <button class="p-2 hover:bg-stone-200 rounded-lg text-stone-400 hover:text-stone-600 transition-colors">
                      <MoreHorizontal class="w-5 h-5" />
                    </button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        
        <!-- Pagination -->
        <div class="border-t border-stone-100 p-4 flex items-center justify-between bg-stone-50/30">
          <div class="text-xs text-stone-500">显示 {{ sortedLeads.length }} 条线索</div>
          <div class="flex gap-2">
            <button class="px-3 py-1 text-xs border border-stone-200 rounded bg-white text-stone-400 disabled:opacity-50" disabled>上一页</button>
            <button class="px-3 py-1 text-xs border border-stone-200 rounded bg-white text-stone-600 hover:bg-stone-50">下一页</button>
          </div>
        </div>
      </template>
    </div>
  </div>
</template>