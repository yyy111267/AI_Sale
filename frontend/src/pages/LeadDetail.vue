<script setup lang="ts">
import { ref, onMounted, computed } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { 
  Building2, 
  MapPin, 
  Globe, 
  Users, 
  Phone, 
  Mail, 
  Calendar, 
  ArrowLeft,
  Sparkles,
  RefreshCw,
  TrendingUp,
  MessageSquare,
  CheckCircle2,
  Clock,
  FileText,
  Database
} from 'lucide-vue-next';
import { getCustomerById, getCustomerContacts, type Customer, type Contact } from '@/api/customers';
import { enrichCustomer } from '@/api/agents';
import { getCustomerConversations, type Conversation } from '@/api/conversations';

const route = useRoute();
const router = useRouter();
const leadId = parseInt(route.params.id as string);

// 状态管理
const loading = ref(true);
const enriching = ref(false);
const customer = ref<Customer | null>(null);
const contacts = ref<Contact[]>([]);
const conversations = ref<Conversation[]>([]);

// 加载客户详情
const loadCustomerData = async () => {
  loading.value = true;
  try {
    // 并行加载客户信息、联系人和对话历史
    const [customerData, contactsData, conversationsData] = await Promise.all([
      getCustomerById(leadId),
      getCustomerContacts(leadId),
      getCustomerConversations(leadId, 20)
    ]);
    
    customer.value = customerData;
    contacts.value = contactsData;
    conversations.value = conversationsData;
  } catch (error) {
    console.error('加载客户数据失败:', error);
    alert('加载客户数据失败');
  } finally {
    loading.value = false;
  }
};

// 数据补全
const handleEnrich = async () => {
  if (!customer.value) return;
  
  enriching.value = true;
  try {
    const result = await enrichCustomer(leadId);
    alert('数据补全成功！');
    // 重新加载客户数据
    await loadCustomerData();
  } catch (error) {
    console.error('数据补全失败:', error);
    alert('数据补全失败');
  } finally {
    enriching.value = false;
  }
};

// 主联系人
const primaryContact = computed(() => {
  return contacts.value.find(c => c.is_decision_maker) || contacts.value[0];
});

// 格式化时间
const formatTime = (dateStr: string) => {
  const date = new Date(dateStr);
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  });
};

// 返回列表
const goBack = () => {
  router.back();
};

// 页面加载
onMounted(() => {
  loadCustomerData();
});
</script>

<template>
  <div class="flex h-full gap-6 overflow-hidden">
    
    <!-- Loading State -->
    <div v-if="loading" class="flex-1 flex items-center justify-center">
      <div class="text-stone-500">加载中...</div>
    </div>

    <!-- Content -->
    <template v-else-if="customer">
      <!-- Left Panel: Customer 360 (2/3) -->
      <div class="flex-[2] flex flex-col gap-6 overflow-y-auto pr-2">
        <!-- Back Button -->
        <button @click="goBack" class="flex items-center gap-1 text-sm text-stone-500 hover:text-stone-900 transition-colors w-fit">
          <ArrowLeft class="w-4 h-4" /> 返回列表
        </button>

        <!-- Basic Info Card -->
        <div class="bg-white rounded-xl border border-stone-200 shadow-sm p-6">
          <div class="flex justify-between items-start mb-6">
            <div class="flex gap-4">
              <div class="w-16 h-16 rounded-lg bg-brand-primary/10 flex items-center justify-center text-brand-primary text-2xl font-bold font-heading">
                {{ customer.name.charAt(0) }}
              </div>
              <div>
                <h1 class="text-2xl font-bold text-stone-900 font-heading">{{ customer.name }}</h1>
                <div class="flex items-center gap-2 mt-2 text-sm text-stone-500">
                  <span v-if="customer.industry" class="px-2 py-0.5 bg-stone-100 rounded text-stone-600">{{ customer.industry }}</span>
                  <span v-if="customer.size">• {{ customer.size }}</span>
                </div>
              </div>
            </div>
            <div class="flex gap-2">
              <button 
                @click="handleEnrich"
                :disabled="enriching"
                class="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-purple-500 to-indigo-600 text-white text-sm font-medium rounded-lg hover:from-purple-600 hover:to-indigo-700 transition-all shadow-sm disabled:opacity-50 disabled:cursor-not-allowed"
              >
                <Database class="w-4 h-4" />
                {{ enriching ? '补全中...' : '数据补全' }}
              </button>
              <button class="px-4 py-2 bg-stone-900 text-white text-sm font-medium rounded-lg hover:bg-stone-800 transition-colors shadow-sm">
                编辑资料
              </button>
            </div>
          </div>

          <div class="grid grid-cols-2 gap-y-4 gap-x-8 text-sm">
            <div class="flex items-center gap-3">
              <Globe class="w-4 h-4 text-stone-400" />
              <span class="text-stone-500 w-16">官方网站</span>
              <a v-if="customer.website" :href="customer.website.startsWith('http') ? customer.website : 'https://' + customer.website" target="_blank" class="text-brand-primary hover:underline">{{ customer.website }}</a>
              <span v-else class="text-stone-400">未知</span>
            </div>
            <div class="flex items-center gap-3">
              <TrendingUp class="w-4 h-4 text-stone-400" />
              <span class="text-stone-500 w-16">融资阶段</span>
              <span class="text-stone-900">{{ customer.financing || '未知' }}</span>
            </div>
            <div v-if="primaryContact" class="flex items-center gap-3">
              <Users class="w-4 h-4 text-stone-400" />
              <span class="text-stone-500 w-16">主要联系人</span>
              <span class="text-stone-900 font-medium">{{ primaryContact.name }} · {{ primaryContact.position || '未知' }}</span>
            </div>
            <div v-if="primaryContact" class="flex items-center gap-3">
              <Phone class="w-4 h-4 text-stone-400" />
              <span class="text-stone-500 w-16">联系电话</span>
              <span class="text-stone-900">{{ primaryContact.phone || '未知' }}</span>
            </div>
          </div>
        </div>

        <!-- AI Score Card -->
        <div class="bg-gradient-to-br from-emerald-50 to-teal-50 rounded-xl border border-emerald-200 shadow-sm p-6">
          <div class="flex items-center justify-between mb-4">
            <h2 class="text-lg font-bold text-stone-900 flex items-center gap-2">
              <Sparkles class="w-5 h-5 text-emerald-600" />
              AI 意向评分
            </h2>
            <div class="text-3xl font-bold text-emerald-600">{{ customer.ai_score || 0 }}/100</div>
          </div>
          <div class="w-full h-3 bg-white/50 rounded-full overflow-hidden">
            <div 
              class="h-full bg-gradient-to-r from-emerald-500 to-teal-500 rounded-full transition-all duration-1000"
              :style="{ width: `${customer.ai_score || 0}%` }"
            ></div>
          </div>
          <div class="mt-4 text-sm text-stone-700">
            <p v-if="customer.ai_score && customer.ai_score >= 80" class="font-medium">🔥 高意向客户，建议立即跟进</p>
            <p v-else-if="customer.ai_score && customer.ai_score >= 60" class="font-medium">⚡ 中意向客户，建议持续培育</p>
            <p v-else class="font-medium">💤 低意向客户，建议长期跟踪</p>
          </div>
        </div>

        <!-- Contacts List -->
        <div v-if="contacts.length > 0" class="bg-white rounded-xl border border-stone-200 shadow-sm p-6">
          <h2 class="text-lg font-bold text-stone-900 mb-4 flex items-center gap-2">
            <Users class="w-5 h-5 text-stone-400" />
            联系人列表 ({{ contacts.length }})
          </h2>
          <div class="space-y-3">
            <div 
              v-for="contact in contacts" 
              :key="contact.id"
              class="flex items-center justify-between p-3 bg-stone-50 rounded-lg hover:bg-stone-100 transition-colors"
            >
              <div>
                <div class="font-medium text-stone-900">{{ contact.name }}</div>
                <div class="text-sm text-stone-500">{{ contact.position || '未知职位' }}</div>
              </div>
              <div class="flex items-center gap-3 text-sm text-stone-600">
                <span v-if="contact.phone">{{ contact.phone }}</span>
                <span v-if="contact.email">{{ contact.email }}</span>
                <span v-if="contact.is_decision_maker" class="px-2 py-0.5 bg-emerald-100 text-emerald-700 rounded text-xs font-medium">决策人</span>
              </div>
            </div>
          </div>
        </div>

        <!-- Timeline / Conversations -->
        <div class="bg-white rounded-xl border border-stone-200 shadow-sm p-6 flex-1">
          <h2 class="text-lg font-bold text-stone-900 mb-6 flex items-center gap-2">
            <Clock class="w-5 h-5 text-stone-400" /> 
            客户动态 ({{ conversations.length }})
          </h2>
          
          <div v-if="conversations.length === 0" class="text-center text-stone-400 py-8">
            <p>暂无对话记录</p>
          </div>

          <div v-else class="relative pl-4 border-l border-stone-100 space-y-6">
            <div v-for="conv in conversations" :key="conv.id" class="relative group">
              <!-- Dot -->
              <div 
                class="absolute -left-[21px] top-1.5 w-3 h-3 rounded-full border-2 border-white shadow-sm bg-blue-500 transition-transform group-hover:scale-125"
              ></div>
              
              <div class="flex gap-3">
                <div class="flex-1 bg-stone-50 p-4 rounded-lg group-hover:bg-stone-100 transition-colors">
                  <div class="flex items-center justify-between mb-2">
                    <div class="flex items-center gap-2">
                      <component :is="MessageSquare" class="w-4 h-4 text-blue-500" />
                      <span class="font-semibold text-stone-900">{{ conv.channel }} - {{ conv.direction }}</span>
                    </div>
                    <span class="text-xs text-stone-400">{{ formatTime(conv.created_at) }}</span>
                  </div>
                  <p class="text-sm text-stone-600">{{ conv.content }}</p>
                  <div v-if="conv.sentiment" class="mt-2">
                    <span class="text-xs px-2 py-0.5 rounded" :class="{
                      'bg-emerald-100 text-emerald-700': conv.sentiment === 'positive',
                      'bg-stone-100 text-stone-700': conv.sentiment === 'neutral',
                      'bg-red-100 text-red-700': conv.sentiment === 'negative'
                    }">
                      {{ conv.sentiment === 'positive' ? '积极' : conv.sentiment === 'neutral' ? '中立' : '消极' }}
                    </span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Right Panel: AI Assistant (1/3) -->
      <div class="flex-1 bg-gradient-to-br from-indigo-50 to-purple-50 rounded-xl border border-indigo-200 shadow-lg p-6 overflow-y-auto">
        <div class="flex items-center gap-2 mb-6">
          <Sparkles class="w-6 h-6 text-indigo-600" />
          <h2 class="text-xl font-bold text-stone-900">Sales Agent 辅助</h2>
        </div>

        <div class="space-y-6">
          <!-- Win Rate -->
          <div class="bg-white rounded-lg p-4 shadow-sm border border-indigo-100">
            <div class="flex items-center justify-between mb-3">
              <span class="text-sm font-medium text-stone-600">预测赢单率</span>
              <span class="text-2xl font-bold text-indigo-600">{{ Math.round((customer.win_rate || 0) * 100) }}%</span>
            </div>
            <div class="w-full h-2 bg-stone-100 rounded-full overflow-hidden">
              <div 
                class="h-full bg-gradient-to-r from-indigo-500 to-purple-500 rounded-full"
                :style="{ width: `${(customer.win_rate || 0) * 100}%` }"
              ></div>
            </div>
          </div>

          <!-- Key Insights -->
          <div class="bg-white rounded-lg p-4 shadow-sm border border-indigo-100">
            <h3 class="text-sm font-semibold text-stone-900 mb-3">关键洞察</h3>
            <div class="space-y-2 text-sm">
              <div class="flex items-start gap-2">
                <CheckCircle2 class="w-4 h-4 text-emerald-500 mt-0.5 flex-shrink-0" />
                <span class="text-stone-700">AI评分 {{ customer.ai_score || 0 }}/100</span>
              </div>
              <div class="flex items-start gap-2">
                <CheckCircle2 class="w-4 h-4 text-emerald-500 mt-0.5 flex-shrink-0" />
                <span class="text-stone-700">当前阶段：{{ customer.current_stage || 'L1' }}</span>
              </div>
              <div class="flex items-start gap-2">
                <CheckCircle2 class="w-4 h-4 text-emerald-500 mt-0.5 flex-shrink-0" />
                <span class="text-stone-700">状态：{{ customer.status || 'New Lead' }}</span>
              </div>
            </div>
          </div>

          <!-- Suggested Script -->
          <div class="bg-white rounded-lg p-4 shadow-sm border border-indigo-100">
            <h3 class="text-sm font-semibold text-stone-900 mb-3">AI 推荐话术</h3>
            <div class="text-sm text-stone-700 leading-relaxed bg-stone-50 p-3 rounded">
              "您好{{ primaryContact?.name || '先生/女士' }}，我是来自 AI CRM 的顾问。注意到贵公司在{{ customer.industry }}领域发展迅速，我们专门为教育行业客户提供智能化解决方案。方便聊聊贵公司当前在销售和客户管理方面的需求吗？"
            </div>
          </div>

          <!-- Action Buttons -->
          <div class="space-y-2">
            <button class="w-full px-4 py-3 bg-indigo-600 text-white rounded-lg font-medium hover:bg-indigo-700 transition-all shadow-sm flex items-center justify-center gap-2">
              <MessageSquare class="w-4 h-4" />
              开始聊天
            </button>
            <button class="w-full px-4 py-3 bg-white text-stone-700 border border-stone-200 rounded-lg font-medium hover:bg-stone-50 transition-all flex items-center justify-center gap-2">
              <RefreshCw class="w-4 h-4" />
              刷新分析
            </button>
          </div>
        </div>
      </div>
    </template>

    <!-- Error State -->
    <div v-else class="flex-1 flex items-center justify-center">
      <div class="text-stone-500">客户不存在</div>
    </div>
  </div>
</template>
