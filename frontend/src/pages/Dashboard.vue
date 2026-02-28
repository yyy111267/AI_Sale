<script setup lang="ts">
import { ref, onMounted, computed } from 'vue';
import { use } from 'echarts/core';
import { CanvasRenderer } from 'echarts/renderers';
import { LineChart, FunnelChart, BarChart, ScatterChart } from 'echarts/charts';
import {
  TitleComponent,
  TooltipComponent,
  LegendComponent,
  GridComponent,
  DataZoomComponent
} from 'echarts/components';
import VChart from 'vue-echarts';
import { 
  BarChart as BarChartIcon, 
  Target, 
  DollarSign, 
  Clock, 
  ArrowUp, 
  ArrowDown, 
  Activity, 
  Filter,
  Download,
  AlertTriangle,
  ChevronDown,
  AlertCircle,
  Bell,
  CheckCircle,
  Info
} from 'lucide-vue-next';
import { getCustomers, type Customer } from '@/api/customers';

// Register ECharts components
use([
  CanvasRenderer,
  LineChart,
  FunnelChart,
  BarChart,
  ScatterChart,
  TitleComponent,
  TooltipComponent,
  LegendComponent,
  GridComponent,
  DataZoomComponent
]);

// 状态管理
const loading = ref(false);
const allCustomers = ref<Customer[]>([]);

// 加载所有客户数据
const loadCustomersData = async () => {
  loading.value = true;
  try {
    const customers = await getCustomers({ limit: 1000 });
    allCustomers.value = customers;
  } catch (error) {
    console.error('加载客户数据失败:', error);
  } finally {
    loading.value = false;
  }
};

// 计算统计数据
const stats = computed(() => {
  const total = allCustomers.value.length;
  const leads = allCustomers.value.filter(c => c.status === 'New Lead').length;
  const opportunities = allCustomers.value.filter(c => c.status === 'Opportunity').length;
  const highScore = allCustomers.value.filter(c => (c.ai_score || 0) >= 80).length;
  const avgScore = total > 0 
    ? Math.round(allCustomers.value.reduce((sum, c) => sum + (c.ai_score || 0), 0) / total)
    : 0;
  const avgWinRate = total > 0
    ? Math.round(allCustomers.value.reduce((sum, c) => sum + ((c.win_rate || 0) * 100), 0) / total)
    : 0;

  return {
    total,
    leads,
    opportunities,
    highScore,
    avgScore,
    avgWinRate
  };
});

// KPI Data
const kpiData = computed(() => [
  {
    id: 'lead',
    title: '总线索数',
    value: stats.value.leads,
    unit: '条',
    trend: 'up',
    trendValue: `${stats.value.leads}条`,
    trendDesc: '当前线索总数',
    icon: BarChartIcon,
    iconClass: 'bg-purple-100 text-purple-600'
  },
  {
    id: 'opportunities',
    title: '商机数量',
    value: stats.value.opportunities,
    unit: '个',
    trend: 'up',
    trendValue: `${stats.value.opportunities}个`,
    trendDesc: '当前商机总数',
    icon: Target,
    iconClass: 'bg-emerald-100 text-emerald-600'
  },
  {
    id: 'avg-score',
    title: '平均 AI 评分',
    value: stats.value.avgScore,
    unit: '分',
    trend: 'up',
    trendValue: `${stats.value.avgScore}分`,
    trendDesc: '所有客户平均评分',
    icon: DollarSign,
    iconClass: 'bg-amber-100 text-amber-600'
  },
  {
    id: 'high-score',
    title: '高分客户',
    value: stats.value.highScore,
    unit: '个',
    trend: 'up',
    trendValue: `${stats.value.highScore}个`,
    trendDesc: '评分 >= 80 的客户',
    icon: Clock,
    iconClass: 'bg-blue-100 text-blue-600'
  },
  {
    id: 'avg-win-rate',
    title: '平均赢单率',
    value: stats.value.avgWinRate,
    unit: '%',
    trend: 'up',
    trendValue: `${stats.value.avgWinRate}%`,
    trendDesc: '所有客户平均赢单率',
    icon: Activity,
    iconClass: 'bg-indigo-100 text-indigo-600'
  }
]);

// Chart Options
const agentPerformanceOption = ref({
  color: ['#8b5cf6', '#f59e0b', '#10b981'],
  tooltip: {
    trigger: 'axis',
    backgroundColor: 'rgba(255, 255, 255, 0.95)',
    borderColor: '#e5e7eb',
    borderWidth: 1,
    textStyle: { color: '#1f2329' }
  },
  legend: {
    data: ['Data Agent 完整度', 'SDR Agent 准确率', 'Sales Agent 采纳率'],
    bottom: 0,
    icon: 'circle'
  },
  grid: {
    left: '3%',
    right: '4%',
    bottom: '10%',
    top: '10%',
    containLabel: true
  },
  xAxis: {
    type: 'category',
    boundaryGap: false,
    data: ['03-01', '03-05', '03-10', '03-15', '03-20', '03-25', '03-30'],
    axisLine: { lineStyle: { color: '#e5e7eb' } },
    axisLabel: { color: '#9ca3af' }
  },
  yAxis: {
    type: 'value',
    min: 0,
    max: 100,
    axisLabel: { color: '#9ca3af', formatter: '{value}%' },
    splitLine: { lineStyle: { color: '#f3f4f6' } }
  },
  series: [
    {
      name: 'Data Agent 完整度',
      type: 'line',
      smooth: true,
      data: [82, 85, 84, 87, 86, 88, 87],
      areaStyle: { opacity: 0.1 }
    },
    {
      name: 'SDR Agent 准确率',
      type: 'line',
      smooth: true,
      data: [78, 80, 82, 81, 83, 82, 82]
    },
    {
      name: 'Sales Agent 采纳率',
      type: 'line',
      smooth: true,
      data: [52, 54, 56, 58, 57, 59, 58]
    }
  ]
});

const funnelOption = ref({
  color: ['#8b5cf6', '#f59e0b', '#10b981', '#3b82f6', '#6366f1'],
  tooltip: {
    trigger: 'item',
    formatter: '{b}: {c}条 ({d}%)'
  },
  series: [
    {
      name: '销售漏斗',
      type: 'funnel',
      left: '10%',
      top: 20,
      bottom: 20,
      width: '80%',
      min: 0,
      max: 100,
      minSize: '0%',
      maxSize: '100%',
      sort: 'descending',
      gap: 2,
      label: {
        show: true,
        position: 'inside',
        formatter: '{b}: {c}'
      },
      itemStyle: {
        borderColor: '#fff',
        borderWidth: 1
      },
      data: [
        { value: 100, name: '线索' },
        { value: 45, name: 'MQL' },
        { value: 28, name: 'SQL' },
        { value: 15, name: '商机' },
        { value: 8, name: '签约' }
      ]
    }
  ]
});

// Alerts Data
const alertFilter = ref('all');
const alerts = ref([
  {
    id: 1,
    type: 'critical',
    title: 'SDR Agent评分漂移异常',
    desc: '最近1小时评分分布异常变化，90%线索评分>80，建议人工复核评分模型',
    time: '2分钟前',
    impact: '15条线索'
  },
  {
    id: 2,
    type: 'warning',
    title: '高价值线索需紧急跟进',
    desc: '线索"上海某K12机构"意向度突增至92分，访问价格页10次，建议立即电话跟进',
    time: '10分钟前',
    meta: ['线索ID: #12345', '评分: 92分']
  },
  {
    id: 3,
    type: 'info',
    title: 'Data Agent数据源不可用',
    desc: '企查查API超时，已自动降级使用搜索引擎+知识库，部分线索数据可能不完整',
    time: '1小时前',
    impact: '3条线索'
  },
  {
    id: 4,
    type: 'success',
    title: '商机"某K12机构"成功签约',
    desc: '合同金额60w/年，AI预测赢单率65%，实际成交，预测准确',
    time: '2小时前'
  }
]);

// Actions
const setAlertFilter = (type: string) => {
  alertFilter.value = type;
};

const getAlertIcon = (type: string) => {
  switch (type) {
    case 'critical': return AlertCircle;
    case 'warning': return AlertTriangle;
    case 'info': return Bell;
    case 'success': return CheckCircle;
    default: return Info;
  }
};

const getAlertClass = (type: string) => {
  switch (type) {
    case 'critical': return 'border-l-red-500 bg-red-50/10';
    case 'warning': return 'border-l-amber-500 bg-amber-50/10';
    case 'info': return 'border-l-blue-500 bg-blue-50/10';
    case 'success': return 'border-l-green-500 bg-green-50/10';
    default: return 'border-l-gray-300';
  }
};

const getIconClass = (type: string) => {
  switch (type) {
    case 'critical': return 'bg-red-100 text-red-600';
    case 'warning': return 'bg-amber-100 text-amber-600';
    case 'info': return 'bg-blue-100 text-blue-600';
    case 'success': return 'bg-green-100 text-green-600';
    default: return 'bg-gray-100 text-gray-600';
  }
};

const getTypeLabel = (type: string) => {
  switch (type) {
    case 'critical': return '严重';
    case 'warning': return '警告';
    case 'info': return '提示';
    case 'success': return '成功';
    default: return '通知';
  }
};

const getTypeLabelClass = (type: string) => {
  switch (type) {
    case 'critical': return 'bg-red-500 text-white';
    case 'warning': return 'bg-amber-500 text-white';
    case 'info': return 'bg-blue-500 text-white';
    case 'success': return 'bg-green-500 text-white';
    default: return 'bg-gray-500 text-white';
  }
};

// 页面加载时获取数据
onMounted(() => {
  loadCustomersData();
});
</script>

<template>
  <div class="p-6 bg-gray-50 min-h-screen overflow-y-auto">
    <!-- Header (Simple placeholder if layout header is not enough) -->
    <div class="mb-6 flex justify-between items-center">
      <h1 class="text-2xl font-bold text-gray-800">监控仪表板</h1>
      <div class="text-sm text-gray-500">最后更新: 刚刚</div>
    </div>

    <!-- KPI Cards Row -->
    <div class="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-5 mb-6">
      <div 
        v-for="kpi in kpiData" 
        :key="kpi.id" 
        class="bg-white rounded-xl p-5 border border-gray-200 shadow-sm hover:shadow-md transition-shadow relative overflow-hidden"
      >
        <div class="flex items-center gap-3 mb-4">
          <div class="w-11 h-11 rounded-lg flex items-center justify-center" :class="kpi.iconClass">
            <component :is="kpi.icon" class="w-6 h-6" />
          </div>
          <div class="text-sm font-medium text-gray-500">{{ kpi.title }}</div>
        </div>
        
        <div class="flex items-baseline gap-1 mb-3">
          <span class="text-3xl font-bold text-gray-900">{{ kpi.value }}</span>
          <span class="text-sm font-medium text-gray-400">{{ kpi.unit }}</span>
        </div>
        
        <div class="flex items-center gap-2 text-sm">
          <span 
            class="flex items-center font-semibold" 
            :class="kpi.trend === 'up' ? 'text-emerald-500' : 'text-blue-500'"
          >
            <ArrowUp v-if="kpi.trend === 'up'" class="w-4 h-4" />
            <ArrowDown v-else class="w-4 h-4" />
            {{ kpi.trendValue }}
          </span>
          <span class="text-xs text-gray-400">{{ kpi.trendDesc }}</span>
        </div>
      </div>
    </div>

    <!-- Charts Row -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
      <!-- Agent Performance Chart -->
      <div class="bg-white rounded-xl border border-gray-200 shadow-sm overflow-hidden">
        <div class="h-14 px-5 border-b border-gray-100 flex items-center justify-between">
          <div class="flex items-center gap-2 text-gray-800 font-semibold">
            <Activity class="w-5 h-5 text-blue-600" />
            <span>Agent 性能监控</span>
          </div>
          <div class="flex gap-3">
            <select class="text-xs border border-gray-200 rounded px-2 py-1 outline-none focus:border-blue-500 bg-white">
              <option>近30天</option>
              <option>近7天</option>
            </select>
            <button class="p-1 text-gray-400 hover:text-blue-600 transition">
              <Download class="w-4 h-4" />
            </button>
          </div>
        </div>
        <div class="p-5 h-[300px]">
          <v-chart class="chart" :option="agentPerformanceOption" autoresize />
        </div>
        <div class="px-5 py-3 bg-gray-50 border-t border-gray-100 flex items-start gap-2 text-xs text-gray-500">
          <Info class="w-4 h-4 text-blue-500 mt-0.5 shrink-0" />
          <span>Data Agent 完整度本周持续上升，SDR Agent 准确率略有波动，建议关注评分漂移</span>
        </div>
      </div>

      <!-- Funnel Chart -->
      <div class="bg-white rounded-xl border border-gray-200 shadow-sm overflow-hidden">
        <div class="h-14 px-5 border-b border-gray-100 flex items-center justify-between">
          <div class="flex items-center gap-2 text-gray-800 font-semibold">
            <Filter class="w-5 h-5 text-blue-600" />
            <span>业务漏斗转化率</span>
          </div>
          <select class="text-xs border border-gray-200 rounded px-2 py-1 outline-none focus:border-blue-500 bg-white">
            <option>本月</option>
            <option>本周</option>
          </select>
        </div>
        <div class="p-5 flex gap-4 h-[300px]">
          <!-- Simple Stats -->
          <div class="w-1/3 flex flex-col justify-between py-2">
            <div v-for="(item, index) in funnelOption.series[0].data" :key="index" class="flex flex-col">
              <span class="text-xs text-gray-400">{{ item.name }}</span>
              <span class="text-lg font-bold text-gray-800">{{ item.value }}<span class="text-xs font-normal text-gray-400 ml-1">条</span></span>
            </div>
          </div>
          <!-- Chart -->
          <div class="w-2/3 h-full">
            <v-chart class="chart" :option="funnelOption" autoresize />
          </div>
        </div>
      </div>
    </div>

    <!-- Alerts Section -->
    <div class="bg-white rounded-xl border border-gray-200 shadow-sm overflow-hidden">
      <div class="h-14 px-5 border-b border-gray-100 flex items-center justify-between">
        <div class="flex items-center gap-2 text-gray-800 font-semibold">
          <AlertTriangle class="w-5 h-5 text-amber-500" />
          <span>实时预警与异常</span>
        </div>
        <div class="flex gap-2">
          <button 
            v-for="type in ['all', 'critical', 'warning', 'info']" 
            :key="type"
            @click="setAlertFilter(type)"
            class="px-3 py-1 rounded text-xs font-medium transition-colors"
            :class="alertFilter === type ? 'bg-blue-600 text-white' : 'bg-gray-100 text-gray-600 hover:bg-gray-200'"
          >
            {{ type === 'all' ? '全部' : getTypeLabel(type) }}
          </button>
        </div>
      </div>
      
      <div class="max-h-[400px] overflow-y-auto">
        <div 
          v-for="alert in alerts.filter(a => alertFilter === 'all' || a.type === alertFilter)" 
          :key="alert.id"
          class="p-4 border-b border-gray-50 flex gap-4 hover:bg-gray-50 transition-colors border-l-4"
          :class="getAlertClass(alert.type)"
        >
          <!-- Icon -->
          <div class="w-10 h-10 rounded-lg flex items-center justify-center shrink-0" :class="getIconClass(alert.type)">
            <component :is="getAlertIcon(alert.type)" class="w-5 h-5" />
          </div>
          
          <!-- Content -->
          <div class="flex-1">
            <div class="flex items-center gap-3 mb-1">
              <span class="px-2 py-0.5 rounded text-[10px] font-bold uppercase tracking-wider" :class="getTypeLabelClass(alert.type)">
                {{ getTypeLabel(alert.type) }}
              </span>
              <span class="text-xs text-gray-400">{{ alert.time }}</span>
            </div>
            <h4 class="text-sm font-bold text-gray-900 mb-1">{{ alert.title }}</h4>
            <p class="text-xs text-gray-600 leading-relaxed mb-2">{{ alert.desc }}</p>
            
            <div v-if="alert.impact || alert.meta" class="flex gap-3 text-xs">
              <span v-if="alert.impact" class="text-gray-500">
                影响范围: <span class="font-semibold text-red-500">{{ alert.impact }}</span>
              </span>
              <template v-if="alert.meta">
                <span v-for="(m, i) in alert.meta" :key="i" class="bg-gray-100 px-2 py-0.5 rounded text-gray-500">
                  {{ m }}
                </span>
              </template>
            </div>
          </div>
          
          <!-- Actions -->
          <div class="flex flex-col gap-2 justify-center shrink-0">
            <button 
              class="px-3 py-1.5 bg-blue-600 text-white text-xs rounded hover:bg-blue-700 transition"
              @click="alert(`正在查看预警详情: ${alert.title}`)"
            >
              查看详情
            </button>
            <button 
              class="px-3 py-1.5 border border-gray-200 text-gray-600 text-xs rounded hover:border-blue-500 hover:text-blue-600 transition bg-white"
              @click="alert(`已标记处理: ${alert.title}`)"
            >
              标记处理
            </button>
          </div>
        </div>
      </div>
      
      <div class="p-3 text-center border-t border-gray-100">
        <button class="text-xs text-blue-600 font-medium hover:underline flex items-center justify-center gap-1 w-full">
          <ChevronDown class="w-3 h-3" />
          加载更多预警
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.chart {
  height: 100%;
  width: 100%;
}
</style>
