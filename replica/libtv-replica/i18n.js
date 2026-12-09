/* Partial UI internationalization: Chinese source -> English / Thai.
 * Dynamic public-page text is translated when an exact dictionary match exists.
 * Long-form academy articles remain in their original language.
 */
(function () {
  const DICT = {
    en: {
      '创作': 'Create', '项目': 'Projects', '资产': 'Assets', '插件': 'Plugins', '社区': 'Community', '任务中心': 'Tasks', '一体化制作台': 'Studio',
      '学院': 'Academy', '创作精选': 'Showcase', '创作者挑战赛': 'Challenges', '企业采购': 'Enterprise',
      '积分超市': 'Credits', '开通会员': 'Membership', '注册/登录': 'Sign in', '画布创作': 'Canvas',
      '对话创作': 'Chat', '新建画布创作': 'New canvas', '调用技能': 'Skills', '开始创作': 'Create',
      '搜索': 'Search', '全部': 'All', '课程广场': 'Courses', '亮点功能': 'Features', '我的课程': 'My courses',
      '返回学院': 'Back to academy', '学习进度': 'Progress', '素材包': 'Materials', 'AI 跟练': 'AI practice',
      '活动时间': 'Dates', '官方规则与报名 ↗': 'Official rules & entry ↗', '登录后报名 / 创作': 'Sign in to enter / create',
      '已完成 ✓': 'Completed ✓', '标记为已读完': 'Mark as completed', '去创作': 'Create',
      '登录后查看': 'Sign in to view', '立即购买': 'Buy now', '阅读教程 ↗': 'Read tutorial ↗',
      '首页': 'Home', '移动端': 'Mobile', '桌面端': 'Desktop', '版本更新记录': 'Release notes',
      '活动规则全文': 'Full campaign rules', '获奖作品': 'Awarded works', '官方规则与报名 ↗': 'Official rules & entry ↗',
      '创建订单': 'Create order', '最近订单': 'Recent orders', '暂无本地订单': 'No local orders',
      '本地演示配额：': 'Local demo quota: ', '支付状态：': 'Payment status: ', '待开通': 'Not connected',
      '保存采购线索': 'Save lead', '公司名称': 'Company', '联系人': 'Contact', '需求': 'Needs',
      '我的项目': 'My projects', '素材库': 'Asset library', '导出备份': 'Export backup', '导入备份': 'Import backup',
      '＋ 新建项目': '+ New project', '返回首页': 'Back home', '关闭': 'Close', '全部作品': 'All works',
      '点赞最多': 'Most liked', '最新发布': 'Newest', '精选排序': 'Featured order',
      '挑战赛': 'Challenges', '活动时间：': 'Dates: ', '已颁奖': 'Awarded', '进行中': 'Ongoing',
      '预报名': 'Pre-registration', '评审中': 'Under review', '个作品': 'works',
      '阅读约 ': 'Read about ', ' 分钟': ' min', '访客可读': 'Public', '学习中': 'In progress',
      '打开': 'Open', '保存': 'Save', '删除': 'Delete', '导出': 'Export', '导入': 'Import', '新建': 'New',
      '查看作品': 'View work', '官方活动页 ↗': 'Official event ↗', '刷新': 'Refresh',
      '创建 TTS 任务': 'Create TTS task', '暂无任务': 'No tasks', '前端错误日志': 'Client errors',
      '技能中心': 'Skill center', '导入 SKILL.md': 'Import SKILL.md', '导出技能备份': 'Export skills',
    },
    th: {
      '创作': 'สร้าง', '项目': 'โปรเจกต์', '资产': 'ทรัพย์สิน', '插件': 'ปลั๊กอิน', '社区': 'ชุมชน', '任务中心': 'งาน', '一体化制作台': 'สตูดิโอ',
      '学院': 'คอร์สเรียน', '创作精选': 'ผลงานเด่น', '创作者挑战赛': 'กิจกรรมประกวด', '企业采购': 'องค์กร',
      '积分超市': 'ร้านเครดิต', '开通会员': 'สมัครสมาชิก', '注册/登录': 'เข้าสู่ระบบ', '画布创作': 'ผ้าใบ',
      '对话创作': 'สนทนา', '新建画布创作': 'สร้างผ้าใบใหม่', '调用技能': 'ใช้สกิล', '开始创作': 'เริ่มสร้าง',
      '搜索': 'ค้นหา', '全部': 'ทั้งหมด', '课程广场': 'คอร์สทั้งหมด', '亮点功能': 'ฟีเจอร์เด่น', '我的课程': 'คอร์สของฉัน',
      '返回学院': 'กลับไปคอร์ส', '学习进度': 'ความคืบหน้า', '素材包': 'ชุดสื่อ', 'AI 跟练': 'ฝึกกับ AI',
      '活动时间': 'ช่วงเวลา', '官方规则与报名 ↗': 'กติกาและสมัครทางการ ↗', '登录后报名 / 创作': 'เข้าสู่ระบบเพื่อสมัคร / สร้าง',
      '已完成 ✓': 'เสร็จแล้ว ✓', '标记为已读完': 'ทำเครื่องหมายว่าอ่านจบ', '去创作': 'ไปสร้าง',
      '登录后查看': 'เข้าสู่ระบบเพื่อดู', '立即购买': 'ซื้อเลย', '阅读教程 ↗': 'อ่านบทเรียน ↗',
      '首页': 'หน้าแรก', '移动端': 'มือถือ', '桌面端': 'เดสก์ท็อป', '版本更新记录': 'บันทึกเวอร์ชัน',
      '活动规则全文': 'กติกากิจกรรมฉบับเต็ม', '获奖作品': 'ผลงานที่ได้รับรางวัล', '官方规则与报名 ↗': 'กติกาและสมัครทางการ ↗',
      '创建订单': 'สร้างคำสั่งซื้อ', '最近订单': 'คำสั่งซื้อล่าสุด', '暂无本地订单': 'ยังไม่มีคำสั่งซื้อ',
      '本地演示配额：': 'โควต้าสาธิตในเครื่อง: ', '支付状态：': 'สถานะการชำระเงิน: ', '待开通': 'ยังไม่เชื่อมต่อ',
      '保存采购线索': 'บันทึกข้อมูลติดต่อ', '公司名称': 'ชื่อบริษัท', '联系人': 'ผู้ติดต่อ', '需求': 'ความต้องการ',
      '我的项目': 'โปรเจกต์ของฉัน', '素材库': 'คลังสื่อ', '导出备份': 'ส่งออกข้อมูลสำรอง', '导入备份': 'นำเข้าข้อมูลสำรอง',
      '＋ 新建项目': '+ โปรเจกต์ใหม่', '返回首页': 'กลับหน้าแรก', '关闭': 'ปิด', '全部作品': 'ผลงานทั้งหมด',
      '点赞最多': 'ไลก์มากสุด', '最新发布': 'เผยแพร่ล่าสุด', '精选排序': 'ลำดับแนะนำ',
      '挑战赛': 'กิจกรรมประกวด', '活动时间：': 'ช่วงเวลา: ', '已颁奖': 'ประกาศรางวัลแล้ว', '进行中': 'กำลังดำเนินการ',
      '预报名': 'ลงทะเบียนล่วงหน้า', '评审中': 'กำลังตัดสิน', '个作品': 'ผลงาน',
      '阅读约 ': 'ใช้เวลาอ่าน ', ' 分钟': ' นาที', '访客可读': 'อ่านได้โดยไม่ต้องเข้าสู่ระบบ', '学习中': 'กำลังเรียน',
      '打开': 'เปิด', '保存': 'บันทึก', '删除': 'ลบ', '导出': 'ส่งออก', '导入': 'นำเข้า', '新建': 'สร้างใหม่',
      '查看作品': 'ดูผลงาน', '官方活动页 ↗': 'กิจกรรมทางการ ↗', '刷新': 'รีเฟรช',
      '创建 TTS 任务': 'สร้างงาน TTS', '暂无任务': 'ยังไม่มีงาน', '前端错误日志': 'ข้อผิดพลาดฝั่งเว็บ',
      '技能中心': 'ศูนย์สกิล', '导入 SKILL.md': 'นำเข้า SKILL.md', '导出技能备份': 'ส่งออกข้อมูลสกิล',
    },
  };
  const PLACEHOLDERS = {
    en: {
      '描述想法、上传参考图或输入 / 调用技能，让 Agent 帮你开始画布创作': 'Describe an idea, upload references, or type / to use a skill',
      '搜索教程、模型或功能': 'Search tutorials, models or features',
      '搜索创作精选': 'Search showcase',
    },
    th: {
      '描述想法、上传参考图或输入 / 调用技能，让 Agent 帮你开始画布创作': 'อธิบายไอเดีย อัปโหลดภาพอ้างอิง หรือพิมพ์ / เพื่อใช้สกิล',
      '搜索教程、模型或功能': 'ค้นหาบทเรียน โมเดล หรือฟีเจอร์',
      '搜索创作精选': 'ค้นหาผลงาน',
    },
  };
  const originals = new WeakMap();
  let lang = localStorage.getItem('libtv-replica:lang') || 'zh';

  function translateTextNode(node) {
    if (!originals.has(node)) originals.set(node, node.nodeValue);
    const source = originals.get(node);
    const key = source.trim();
    if (!key) return;
    const table = DICT[lang] || {};
    if (table[key]) {
      const lead = source.match(/^\s*/)[0];
      const tail = source.match(/\s*$/)[0];
      node.nodeValue = lead + table[key] + tail;
    } else if (lang === 'zh') {
      node.nodeValue = source;
    }
  }

  function apply(root = document.body) {
    if (lang !== 'zh') {
      const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
      const nodes = [];
      while (walker.nextNode()) nodes.push(walker.currentNode);
      nodes.forEach(translateTextNode);
    }
    if (lang === 'zh') {
      const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
      while (walker.nextNode()) {
        const node = walker.currentNode;
        if (originals.has(node)) node.nodeValue = originals.get(node);
      }
    }
    document.querySelectorAll('input[placeholder], textarea[placeholder]').forEach((el) => {
      if (!el.dataset.zhPlaceholder) el.dataset.zhPlaceholder = el.placeholder;
      const source = el.dataset.zhPlaceholder;
      el.placeholder = (PLACEHOLDERS[lang] || {})[source] || source;
    });
    document.documentElement.lang = lang === 'zh' ? 'zh-CN' : lang;
  }

  function injectSelector() {
    const actions = document.querySelector('.top-actions');
    if (!actions || document.querySelector('#lang-select')) return;
    const select = document.createElement('select');
    select.id = 'lang-select';
    select.setAttribute('aria-label', 'Language');
    select.innerHTML = '<option value="zh">中文</option><option value="en">EN</option><option value="th">ไทย</option>';
    select.value = lang;
    select.addEventListener('change', () => {
      lang = select.value;
      localStorage.setItem('libtv-replica:lang', lang);
      apply();
    });
    actions.prepend(select);
  }

  document.addEventListener('DOMContentLoaded', () => {
    injectSelector();
    apply();
    const observer = new MutationObserver((mutations) => {
      if (lang === 'zh') return;
      for (const m of mutations) {
        m.addedNodes.forEach((node) => {
          if (node.nodeType === Node.ELEMENT_NODE) apply(node);
        });
      }
    });
    observer.observe(document.body, { childList: true, subtree: true });
  });
})();
