export interface User {
  id: string;
  name: string;
  avatar: string;
}

export interface Message {
  id: string;
  type: 'user' | 'agent';
  agent?: 'data' | 'sdr' | 'sales';
  content: string | object;
  contentType?: 'text' | 'progress' | 'structured' | 'typing' | 'intro';
  timestamp: string;
}

export interface Agent {
  id: 'data' | 'sdr' | 'sales';
  name: string;
  icon: string;
  desc: string;
  status: 'idle' | 'active' | 'running' | 'completed' | 'pending';
  badge?: string;
}

export const currentUser: User = {
  id: 'u1',
  name: '张三',
  avatar: '张'
};

export const agents: Agent[] = [
  {
    id: 'data',
    name: 'Data Agent',
    icon: '🔍',
    desc: '线索挖掘',
    status: 'completed',
    badge: '✓'
  },
  {
    id: 'sdr',
    name: 'SDR Agent',
    icon: '📊',
    desc: '线索筛选',
    status: 'active', // Currently active
    badge: '⚡'
  },
  {
    id: 'sales',
    name: 'Sales Agent',
    icon: '💬',
    desc: '需求挖掘',
    status: 'pending',
    badge: '3'
  }
];

export const conversationHistory: Message[] = [
  {
    id: 'msg-welcome',
    type: 'agent',
    agent: 'sales',
    content: {
      title: '欢迎使用 AI CRM',
      intro: '我可以帮助您快速完成从线索到成交的关键工作。',
      features: [
        '线索挖掘',
        '线索清洗和评分',
        '销售话术生成'
      ],
      options: [
        '开始线索挖掘',
        '进行线索清洗和评分',
        '生成销售话术'
      ],
      shortcuts: [
        '线索挖掘 /find',
        '清洗评分 /score',
        '话术生成 /script',
        '创建 ICP /icp',
        '导出线索 /export',
        '生成会议纪要 /minutes'
      ]
    },
    contentType: 'intro',
    timestamp: '刚刚'
  }
];

export const contextData = {
  data: {
    leads: [
      { id: 1, name: '上海某K12机构', icp: 85, confidence: 92, selected: true },
      { id: 2, name: '上海某在线教育', icp: 82, confidence: 88, selected: true },
      { id: 3, name: '某少儿英语', icp: 78, confidence: 85, selected: false },
      { id: 4, name: '某艺术培训', icp: 75, confidence: 80, selected: false },
      { id: 5, name: '某编程教育', icp: 72, confidence: 78, selected: false },
    ]
  },
  sdr: {
    distribution: { high: 43, medium: 29, low: 28 },
    anomalies: [
      { name: '上海某K12机构', desc: '高频访问可能是竞对调研', type: 'warning' },
      { name: '某教育公司', desc: '长期未活跃突然激活', type: 'info' }
    ]
  },
  sales: {
    meeting: {
      date: '2025-03-10',
      customer: '上海某K12机构 - 李总',
      highlights: [
        { label: '需求', value: '定制化AI教学助手' },
        { label: '预算', value: '50-80w/年' },
        { label: '决策人', value: '李总（教学总监）' }
      ]
    },
    winRate: 65,
    factors: {
      positive: ['需求明确，预算充足', '决策人已接触'],
      risk: ['竞品价格低15%', '客户担心实施周期长'],
      suggestion: ['强调ROI（12个月回本）', '提供分期付款方案']
    }
  }
};

// 线索管理多维表格数据（来源：线索挖掘智能体）
export const leadManagementData = [
  {
    id: 1,
    company: '绿源新能源科技有限公司',
    productNeed: '智能生产设备',
    relatedCustomer: '阿里巴巴',
    currentStage: 'L4-转化合格',
    channelName: 'AI生成',
    channelCategory: 'ai-generated',
    channelCategoryText: 'AI生成',
    sourceDetail: '环评公示',
    region: '浙江·杭州',
    industry: '新能源',
    contact: '张三',
    phone: '138****5678',
    position: '采购经理',
    decisionRole: '关键决策人',
    needDesc: '需采购10台智能生产设备，要求3个月内交付。',
    painPoint: '需要降低产线设备成本',
    needTag: '智能生产设备',
    budget: '100-200万',
    decisionTime: '本月内',
    competitors: '-',
    aiProfile: '新能源行业头部企业，产线扩建期，采购意向强。',
    aiStrategy: '主推高性价比方案，强调ROI回报周期。',
    aiScore: 92,
    intent: 'hot',
    aiInsight: '购买意向强烈，转化机会大',
    owner: '张销售',
    createdBy: '张销售',
    lastFollow: '2小时前',
    followCount: 5,
    stayDays: 3,
    priority: '高',
    status: 'high-intent'
  },
  {
    id: 2,
    company: '星河半导体制造',
    productNeed: '自动化升级改造',
    relatedCustomer: '腾讯',
    currentStage: 'L2-需求确认中',
    channelName: '企查查',
    channelCategory: 'data-provider',
    channelCategoryText: '第三方数据服务商',
    sourceDetail: '项目情报监控',
    region: '江苏·苏州',
    industry: '半导体',
    contact: '李四',
    phone: '139****1234',
    position: '生产总监',
    decisionRole: '影响者',
    needDesc: '老旧产线自动化升级改造项目。',
    painPoint: '产能提升、自动化改造',
    needTag: '自动化升级改造',
    budget: '50-100万',
    decisionTime: '本季度',
    competitors: '-',
    aiProfile: '半导体行业，升级需求明确，预算待确认。',
    aiStrategy: '提供定制化方案，建议技术团队现场勘察。',
    aiScore: 85,
    intent: 'warm',
    aiInsight: '需进一步确认预算和决策链',
    owner: '李顾问',
    createdBy: '李顾问',
    lastFollow: '昨天',
    followCount: 3,
    stayDays: 5,
    priority: '中',
    status: 'need-confirm'
  },
  {
    id: 3,
    company: '恒信新材料',
    productNeed: '设备更新换代',
    relatedCustomer: '-',
    currentStage: 'L1-初步接触',
    channelName: '企业微信',
    channelCategory: 'enterprise',
    channelCategoryText: '企业协作',
    sourceDetail: '官网落地页表单',
    region: '广东·深圳',
    industry: '新材料',
    contact: '王五',
    phone: '136****9876',
    position: '厂长',
    decisionRole: '一般员工',
    needDesc: '咨询设备更新换代方案。',
    painPoint: '设备老化、维护成本高',
    needTag: '设备更新换代',
    budget: '待确认',
    decisionTime: '半年内',
    competitors: '-',
    aiProfile: '官网表单主动咨询，预算不明确。',
    aiStrategy: '先了解现有设备情况，提供对比分析报告。',
    aiScore: 78,
    intent: 'warm',
    aiInsight: '预算不明确，需要培育',
    owner: '王经理',
    createdBy: '王经理',
    lastFollow: '3天前',
    followCount: 1,
    stayDays: 7,
    priority: '中',
    status: 'contact'
  },
  {
    id: 4,
    company: '华信智能制造',
    productNeed: '数字化工厂解决方案',
    relatedCustomer: '美的集团',
    currentStage: 'L4-转化合格',
    channelName: 'Product Hunt',
    channelCategory: 'ai-tool',
    channelCategoryText: 'AI工具导航',
    sourceDetail: '产品发布推广',
    region: '上海·浦东',
    industry: '智能制造',
    contact: '赵六',
    phone: '137****4567',
    position: 'CTO',
    decisionRole: '关键决策人',
    needDesc: '数字化工厂整体方案，含MES与设备联接。',
    painPoint: '智能化转型、数字工厂',
    needTag: '数字化工厂',
    budget: '300-500万',
    decisionTime: '本季度',
    competitors: '-',
    aiProfile: '制造业头部企业，项目推进快。',
    aiStrategy: '强调实施周期与标准化交付能力。',
    aiScore: 95,
    intent: 'hot',
    aiInsight: '高质量线索，转化机会大',
    owner: '张销售',
    createdBy: '张销售',
    lastFollow: '30分钟前',
    followCount: 4,
    stayDays: 2,
    priority: '高',
    status: 'high-intent'
  },
  {
    id: 5,
    company: '新创环保科技',
    productNeed: '废气处理设备',
    relatedCustomer: '-',
    currentStage: 'L2-需求确认中',
    channelName: '知识服务平台',
    channelCategory: 'knowledge',
    channelCategoryText: '知识服务与内容平台',
    sourceDetail: '行业报告线索',
    region: '山东·青岛',
    industry: '环保',
    contact: '刘强',
    phone: '135****3344',
    position: '设备科长',
    decisionRole: '影响者',
    needDesc: '建设环保废气处理系统。',
    painPoint: '环保合规压力、排放指标',
    needTag: '废气处理',
    budget: '80-120万',
    decisionTime: '下月',
    competitors: 'A厂商',
    aiProfile: '政策驱动项目，决策链较长。',
    aiStrategy: '提供合规材料与过往案例。',
    aiScore: 81,
    intent: 'warm',
    aiInsight: '项目明确但需推动决策',
    owner: '李顾问',
    createdBy: '李顾问',
    lastFollow: '今天',
    followCount: 2,
    stayDays: 4,
    priority: '中',
    status: 'need-confirm'
  },
  {
    id: 6,
    company: '锐新机器人',
    productNeed: '工业机器人及自动化产线',
    relatedCustomer: '海尔',
    currentStage: 'L3-方案沟通中',
    channelName: 'AI生成',
    channelCategory: 'ai-generated',
    channelCategoryText: 'AI生成',
    sourceDetail: '招投标公告',
    region: '北京',
    industry: '机器人',
    contact: '周杰',
    phone: '131****7788',
    position: '工程经理',
    decisionRole: '影响者',
    needDesc: '采购自动化产线与机器人系统。',
    painPoint: '产线效率、人工成本高',
    needTag: '产线自动化',
    budget: '200-300万',
    decisionTime: '两个月内',
    competitors: 'B厂商',
    aiProfile: '制造业扩产阶段，对交付周期敏感。',
    aiStrategy: '强调交付保障与售后能力。',
    aiScore: 88,
    intent: 'warm',
    aiInsight: '意向较强，需推进方案细节',
    owner: '王经理',
    createdBy: '王经理',
    lastFollow: '1小时前',
    followCount: 3,
    stayDays: 6,
    priority: '中',
    status: 'in-progress'
  }
];
