/* Partial UI internationalization: Chinese source -> English / Thai.
 * Dynamic public-page text is translated when an exact dictionary match exists.
 * Long-form academy articles remain in their original language.
 */
(function () {
  const DICT = {
    en: {
      '创作': 'Create', '项目': 'Projects', '资产': 'Assets', '插件': 'Plugins', '社区': 'Community', '任务中心': 'Tasks', '通知': 'Notifications', '命令面板': 'Command palette', '搜索命令或页面': 'Search commands or pages', '搜索命令': 'Search commands', '通知中心': 'Notifications', '暂无通知。': 'No notifications.', '全部标为已读': 'Mark all as read', '关闭': 'Close', '一体化制作台': 'Studio',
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
      '搜索提示词、模型或附件': 'Search prompts, models or attachments', '搜索创作记录': 'Search history', '创作模式': 'Creation mode', '全部模式': 'All modes', '画布创作': 'Canvas', '对话创作': 'Chat', '没有匹配的创作记录。': 'No matching history.',
      '我的项目': 'My projects', '搜索项目': 'Search projects', '复制': 'Duplicate',
      '全选当前': 'Select visible', '批量附加': 'Attach selected', '批量删除': 'Delete selected',
      '搜索素材名称或类型': 'Search assets by name or type', '搜索素材': 'Search assets', '素材类型': 'Asset type', '全部类型': 'All types', '图片': 'Images', '视频': 'Videos', '音频': 'Audio', '没有匹配的素材。': 'No matching assets.', '素材库': 'Asset library', '导出备份': 'Export backup', '导入备份': 'Import backup',
      '＋ 新建项目': '+ New project', '返回首页': 'Back home', '关闭': 'Close', '全部作品': 'All works',
      '刷新精选': 'Refresh showcase', '点赞最多': 'Most liked', '最新发布': 'Newest', '精选排序': 'Featured order',
      '挑战赛': 'Challenges', '搜索活动名称或奖励': 'Search campaigns or rewards', '搜索活动': 'Search campaigns', '活动状态': 'Campaign status', '全部状态': 'All statuses', '没有匹配的活动。': 'No matching campaigns.', '活动时间：': 'Dates: ', '已颁奖': 'Awarded', '进行中': 'Ongoing',
      '预报名': 'Pre-registration', '评审中': 'Under review', '个作品': 'works',
      '阅读约 ': 'Read about ', ' 分钟': ' min', '访客可读': 'Public', '学习中': 'In progress',
      '打开': 'Open', '保存': 'Save', '删除': 'Delete', '导出': 'Export', '导入': 'Import', '新建': 'New',
      '查看作品': 'View work', '官方活动页 ↗': 'Official event ↗', '刷新': 'Refresh',
      '搜索任务 ID、类型或结果': 'Search task ID, kind or result', '搜索任务': 'Search tasks', '任务状态': 'Task status', '全部状态': 'All statuses', '没有匹配的任务。': 'No matching tasks.',
      '存入素材库': 'Save to assets', '创建 TTS 任务': 'Create TTS task', '暂无任务': 'No tasks', '前端错误日志': 'Client errors',
      '技能中心': 'Skill center', '导入 SKILL.md': 'Import SKILL.md', '导出技能备份': 'Export skills',
      '旁白音量': 'Narration volume', 'BGM 音量': 'BGM volume', '字幕位置': 'Subtitle position', '底部': 'Bottom', '顶部': 'Top', '字幕字号': 'Subtitle font size', '描边粗细': 'Outline width',
      '素材入点（秒）': 'Source trim start (sec)', '速度': 'Speed', '图片运镜': 'Image motion', '静止': 'Static', '缓慢推近': 'Slow push in', '缓慢拉远': 'Slow pull out', '向左平移': 'Pan left', '向右平移': 'Pan right', '调色': 'Color grade', '原色': 'Original', '电影感': 'Cinematic', '暖色': 'Warm', '冷色': 'Cool', '黑白': 'Mono', '转场': 'Transition', '硬切': 'Cut', '淡入淡出': 'Fade', '批量时长': 'Batch duration', '应用到全部': 'Apply to all', '秒': 'sec', '复制镜头': 'Duplicate shot', '渲染版本': 'Render versions', '设为当前成片': 'Set as current cut', '草稿预览': 'Draft preview', '正式成片': 'Final cut', '播放': 'Play', '版本历史': 'Version history', '恢复': 'Restore', '暂无历史版本。重新生成分镜前会自动保存当前版本。': 'No versions yet. The current version is saved before regenerating the storyboard.', '关闭': 'Close',
      'AI Editor 导入': 'Import AI Editor', 'AI Editor 导出': 'Export AI Editor',
      '使用 Chrome / Edge 的目录授权读取当前会话中的视频、图片和音频；文件不会上传。': 'Authorize a folder in Chrome / Edge to read videos, images and audio for this session; files stay local.',
      '保存机位': 'Save camera', '俯仰 Pitch': 'Pitch', '导出机位 JSON': 'Export camera JSON',
      '页面不存在': 'Page not found', '地址可能已变更，或该公开页面尚未收录。': 'The address may have changed, or this public page is not archived yet.', '返回首页': 'Back to home',
      '移动下载状态': 'Mobile download status', '2026-12-11 核验：官方 /mobile 公开页返回 404，首页入口未提供可核验的安装包或二维码。本页保留此前公开产品介绍，不生成虚构下载码。': 'Checked on 2026-12-11: the official /mobile page returns 404 and the home entry provides no verifiable installer or QR code. This page keeps the earlier public product introduction and does not generate a fake download code.', '前往官方首页核对 ↗': 'Check the official home ↗',
      '官方稳定版安装包': 'Official stable installers', '直接从 LibTV 官方 CDN 下载；SHA-256 可用于校验安装包。': 'Download directly from the official LibTV CDN; use SHA-256 to verify the installer.',
      '本地 / NAS 素材读取': 'Local / NAS media access', '本地 Agent 连接': 'Local agent connection',
      '本地保存 · 无需模型': 'Saved locally · no model required', '机位 Yaw': 'Camera yaw',
      '检测本机 AI Editor 桥接与技能目录；官方插件授权和市场安装仍需 LibTV 账号。': 'Check the local AI Editor bridge and skill catalog; official plugin authorization and marketplace installation still require a LibTV account.',
      '角色 A': 'Actor A', '角色 X': 'Actor X', '轻量机位预演': 'Lightweight camera previs',
      '选择本地素材目录': 'Choose media folder', '重新检测': 'Check again', '镜头': 'Lens',
      '机位快照': 'Camera snapshots', '拍摄当前机位': 'Capture current camera', '暂无快照。': 'No snapshots yet.',
      '发送到分镜': 'Send to storyboard', '应用 3D 机位': 'Apply 3D camera',
      'AI Editor：未连接（文件导入/导出仍可用）': 'AI Editor: disconnected (file import/export still available)',
      'AI Editor：需启动本地 server.app': 'AI Editor: start local server.app',
      '旁白音量': 'Narration volume', 'BGM 音量': 'BGM volume', '字幕位置': 'Subtitle position', '底部': 'Bottom', '顶部': 'Top', '字幕字号': 'Subtitle font size', '描边粗细': 'Outline width',
      '素材入点（秒）': 'Source trim start (sec)', '速度': 'Speed', '图片运镜': 'Image motion', '静止': 'Static', '缓慢推近': 'Slow push in', '缓慢拉远': 'Slow pull out', '向左平移': 'Pan left', '向右平移': 'Pan right', '调色': 'Color grade', '原色': 'Original', '电影感': 'Cinematic', '暖色': 'Warm', '冷色': 'Cool', '黑白': 'Mono', '转场': 'Transition', '硬切': 'Cut', '淡入淡出': 'Fade', '批量时长': 'Batch duration', '应用到全部': 'Apply to all', '秒': 'sec', '复制镜头': 'Duplicate shot', '渲染版本': 'Render versions', '设为当前成片': 'Set as current cut', '草稿预览': 'Draft preview', '正式成片': 'Final cut', '播放': 'Play', '版本历史': 'Version history', '恢复': 'Restore', '暂无历史版本。重新生成分镜前会自动保存当前版本。': 'No versions yet. The current version is saved before regenerating the storyboard.', '关闭': 'Close',
      'AI Editor 导入': 'Import AI Editor', 'AI Editor 导出': 'Export AI Editor',
      '使用 Chrome / Edge 的目录授权读取当前会话中的视频、图片和音频；文件不会上传。': 'Authorize a folder in Chrome / Edge to read videos, images and audio for this session; files stay local.',
      '保存机位': 'Save camera', '俯仰 Pitch': 'Pitch', '导出机位 JSON': 'Export camera JSON',
      '页面不存在': 'Page not found', '地址可能已变更，或该公开页面尚未收录。': 'The address may have changed, or this public page is not archived yet.', '返回首页': 'Back to home',
      '移动下载状态': 'Mobile download status', '2026-12-11 核验：官方 /mobile 公开页返回 404，首页入口未提供可核验的安装包或二维码。本页保留此前公开产品介绍，不生成虚构下载码。': 'Checked on 2026-12-11: the official /mobile page returns 404 and the home entry provides no verifiable installer or QR code. This page keeps the earlier public product introduction and does not generate a fake download code.', '前往官方首页核对 ↗': 'Check the official home ↗',
      '官方稳定版安装包': 'Official stable installers', '直接从 LibTV 官方 CDN 下载；SHA-256 可用于校验安装包。': 'Download directly from the official LibTV CDN; use SHA-256 to verify the installer.',
      '本地 / NAS 素材读取': 'Local / NAS media access', '本地 Agent 连接': 'Local agent connection',
      '本地保存 · 无需模型': 'Saved locally · no model required', '机位 Yaw': 'Camera yaw',
      '检测本机 AI Editor 桥接与技能目录；官方插件授权和市场安装仍需 LibTV 账号。': 'Check the local AI Editor bridge and skill catalog; official plugin authorization and marketplace installation still require a LibTV account.',
      '角色 A': 'Actor A', '角色 X': 'Actor X', '轻量机位预演': 'Lightweight camera previs',
      '选择本地素材目录': 'Choose media folder', '重新检测': 'Check again', '镜头': 'Lens',
      '机位快照': 'Camera snapshots', '拍摄当前机位': 'Capture current camera', '暂无快照。': 'No snapshots yet.',
      '发送到分镜': 'Send to storyboard', '应用 3D 机位': 'Apply 3D camera',
      'AI Editor：未连接（文件导入/导出仍可用）': 'AI Editor: disconnected (file import/export still available)',
      'AI Editor：需启动本地 server.app': 'AI Editor: start local server.app',
    },
    th: {
      '创作': 'สร้าง', '项目': 'โปรเจกต์', '资产': 'ทรัพย์สิน', '插件': 'ปลั๊กอิน', '社区': 'ชุมชน', '任务中心': 'งาน', '通知': 'การแจ้งเตือน', '命令面板': 'แผงคำสั่ง', '搜索命令或页面': 'ค้นหาคำสั่งหรือหน้า', '搜索命令': 'ค้นหาคำสั่ง', '通知中心': 'การแจ้งเตือน', '暂无通知。': 'ไม่มีการแจ้งเตือน', '全部标为已读': 'ทำเครื่องหมายอ่านแล้วทั้งหมด', '关闭': 'ปิด', '一体化制作台': 'สตูดิโอ',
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
      '搜索提示词、模型或附件': 'ค้นหาพรอมป์ โมเดล หรือไฟล์แนบ', '搜索创作记录': 'ค้นหาประวัติ', '创作模式': 'โหมดสร้าง', '全部模式': 'ทุกโหมด', '画布创作': 'ผ้าใบ', '对话创作': 'สนทนา', '没有匹配的创作记录。': 'ไม่มีประวัติที่ตรงกัน',
      '我的项目': 'โปรเจกต์ของฉัน', '搜索项目': 'ค้นหาโปรเจกต์', '复制': 'ทำสำเนา',
      '全选当前': 'เลือกที่แสดง', '批量附加': 'แนบที่เลือก', '批量删除': 'ลบที่เลือก',
      '搜索素材名称或类型': 'ค้นหาชื่อหรือประเภทสื่อ', '搜索素材': 'ค้นหาสื่อ', '素材类型': 'ประเภทสื่อ', '全部类型': 'ทุกประเภท', '图片': 'รูปภาพ', '视频': 'วิดีโอ', '音频': 'เสียง', '没有匹配的素材。': 'ไม่มีสื่อที่ตรงกัน', '素材库': 'คลังสื่อ', '导出备份': 'ส่งออกข้อมูลสำรอง', '导入备份': 'นำเข้าข้อมูลสำรอง',
      '＋ 新建项目': '+ โปรเจกต์ใหม่', '返回首页': 'กลับหน้าแรก', '关闭': 'ปิด', '全部作品': 'ผลงานทั้งหมด',
      '刷新精选': 'รีเฟรชผลงาน', '点赞最多': 'ไลก์มากสุด', '最新发布': 'เผยแพร่ล่าสุด', '精选排序': 'ลำดับแนะนำ',
      '挑战赛': 'กิจกรรมประกวด', '搜索活动名称或奖励': 'ค้นหากิจกรรมหรือรางวัล', '搜索活动': 'ค้นหากิจกรรม', '活动状态': 'สถานะกิจกรรม', '全部状态': 'ทุกสถานะ', '没有匹配的活动。': 'ไม่มีกิจกรรมที่ตรงกัน', '活动时间：': 'ช่วงเวลา: ', '已颁奖': 'ประกาศรางวัลแล้ว', '进行中': 'กำลังดำเนินการ',
      '预报名': 'ลงทะเบียนล่วงหน้า', '评审中': 'กำลังตัดสิน', '个作品': 'ผลงาน',
      '阅读约 ': 'ใช้เวลาอ่าน ', ' 分钟': ' นาที', '访客可读': 'อ่านได้โดยไม่ต้องเข้าสู่ระบบ', '学习中': 'กำลังเรียน',
      '打开': 'เปิด', '保存': 'บันทึก', '删除': 'ลบ', '导出': 'ส่งออก', '导入': 'นำเข้า', '新建': 'สร้างใหม่',
      '查看作品': 'ดูผลงาน', '官方活动页 ↗': 'กิจกรรมทางการ ↗', '刷新': 'รีเฟรช',
      '搜索任务 ID、类型或结果': 'ค้นหา ID งาน ประเภท หรือผลลัพธ์', '搜索任务': 'ค้นหางาน', '任务状态': 'สถานะงาน', '全部状态': 'ทุกสถานะ', '没有匹配的任务。': 'ไม่มีงานที่ตรงกัน',
      '存入素材库': 'บันทึกลงคลังสื่อ', '创建 TTS 任务': 'สร้างงาน TTS', '暂无任务': 'ยังไม่มีงาน', '前端错误日志': 'ข้อผิดพลาดฝั่งเว็บ',
      '技能中心': 'ศูนย์สกิล', '导入 SKILL.md': 'นำเข้า SKILL.md', '导出技能备份': 'ส่งออกข้อมูลสกิล',
      '旁白音量': 'ระดับเสียงพากย์', 'BGM 音量': 'ระดับเสียง BGM', '字幕位置': 'ตำแหน่งคำบรรยาย', '底部': 'ด้านล่าง', '顶部': 'ด้านบน', '字幕字号': 'ขนาดตัวอักษรคำบรรยาย', '描边粗细': 'ความหนาขอบ',
      '素材入点（秒）': 'จุดเริ่มสื่อ (วินาที)', '速度': 'ความเร็ว', '图片运镜': 'การเคลื่อนกล้องภาพนิ่ง', '静止': 'อยู่กับที่', '缓慢推近': 'ค่อยๆ ซูมเข้า', '缓慢拉远': 'ค่อยๆ ซูมออก', '向左平移': 'แพนซ้าย', '向右平移': 'แพนขวา', '调色': 'โทนสี', '原色': 'สีเดิม', '电影感': 'ภาพยนตร์', '暖色': 'โทนอุ่น', '冷色': 'โทนเย็น', '黑白': 'ขาวดำ', '转场': 'ทรานสิชัน', '硬切': 'ตัดทันที', '淡入淡出': 'เฟดเข้า-ออก', '批量时长': 'ระยะเวลารวม', '应用到全部': 'ใช้กับทั้งหมด', '秒': 'วินาที', '复制镜头': 'ทำสำเนาช็อต', '渲染版本': 'เวอร์ชันเรนเดอร์', '设为当前成片': 'ตั้งเป็นฉบับปัจจุบัน', '草稿预览': 'พรีวิวร่าง', '正式成片': 'ไฟล์จริง', '播放': 'เล่น', '版本历史': 'ประวัติเวอร์ชัน', '恢复': 'กู้คืน', '暂无历史版本。重新生成分镜前会自动保存当前版本。': 'ยังไม่มีเวอร์ชัน ระบบจะบันทึกเวอร์ชันปัจจุบันก่อนสร้างสตอรี่บอร์ดใหม่', '关闭': 'ปิด',
      'AI Editor 导入': 'นำเข้า AI Editor', 'AI Editor 导出': 'ส่งออก AI Editor',
      '使用 Chrome / Edge 的目录授权读取当前会话中的视频、图片和音频；文件不会上传。': 'อนุญาตโฟลเดอร์ใน Chrome / Edge เพื่ออ่านวิดีโอ รูปภาพ และเสียงในเซสชันนี้ ไฟล์จะไม่ถูกอัปโหลด',
      '保存机位': 'บันทึกมุมกล้อง', '俯仰 Pitch': 'พิตช์', '导出机位 JSON': 'ส่งออก JSON มุมกล้อง',
      '页面不存在': 'ไม่พบหน้า', '地址可能已变更，或该公开页面尚未收录。': 'ที่อยู่อาจเปลี่ยนไป หรือหน้าสาธารณะนี้ยังไม่ได้จัดเก็บ', '返回首页': 'กลับหน้าแรก',
      '移动下载状态': 'สถานะดาวน์โหลดมือถือ', '2026-12-11 核验：官方 /mobile 公开页返回 404，首页入口未提供可核验的安装包或二维码。本页保留此前公开产品介绍，不生成虚构下载码。': 'ตรวจสอบเมื่อ 2026-12-11: หน้า /mobile ทางการคืนค่า 404 และเมนูหน้าแรกไม่มีตัวติดตั้งหรือ QR ที่ตรวจสอบได้ หน้านี้เก็บคำแนะนำผลิตภัณฑ์สาธารณะก่อนหน้า และไม่สร้างรหัสดาวน์โหลดปลอม', '前往官方首页核对 ↗': 'ตรวจสอบหน้าแรกทางการ ↗',
      '官方稳定版安装包': 'ตัวติดตั้งเสถียรทางการ', '直接从 LibTV 官方 CDN 下载；SHA-256 可用于校验安装包。': 'ดาวน์โหลดจาก CDN ทางการของ LibTV โดยตรง และใช้ SHA-256 ตรวจสอบไฟล์', '下载 ': 'ดาวน์โหลด ', ' 版': '',
      '本地 / NAS 素材读取': 'อ่านสื่อในเครื่อง / NAS', '本地 Agent 连接': 'การเชื่อมต่อเอเจนต์ในเครื่อง',
      '本地保存 · 无需模型': 'บันทึกในเครื่อง · ไม่ต้องใช้โมเดล', '机位 Yaw': 'ยอว์กล้อง',
      '检测本机 AI Editor 桥接与技能目录；官方插件授权和市场安装仍需 LibTV 账号。': 'ตรวจสอบบริดจ์ AI Editor และแคตตาล็อกสกิลในเครื่อง การอนุญาตปลั๊กอินทางการและการติดตั้งจากตลาดยังต้องใช้บัญชี LibTV',
      '角色 A': 'นักแสดง A', '角色 X': 'ตำแหน่งนักแสดง X', '轻量机位预演': 'พรีวิวมุมกล้องแบบเบา',
      '选择本地素材目录': 'เลือกโฟลเดอร์สื่อ', '重新检测': 'ตรวจอีกครั้ง', '镜头': 'เลนส์',
      '机位快照': 'ภาพมุมกล้อง', '拍摄当前机位': 'บันทึกมุมกล้องปัจจุบัน', '暂无快照。': 'ยังไม่มีภาพบันทึก',
      '发送到分镜': 'ส่งไปยังสตอรี่บอร์ด', '应用 3D 机位': 'ใช้มุมกล้อง 3D',
      'AI Editor：未连接（文件导入/导出仍可用）': 'AI Editor: ไม่เชื่อมต่อ (ยังนำเข้า/ส่งออกไฟล์ได้)',
      'AI Editor：需启动本地 server.app': 'AI Editor: โปรดเริ่ม server.app ในเครื่อง',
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
  const EXTRA = window.LIBTV_I18N_EXTRA || {};
  Object.entries(EXTRA).forEach(([code, pack]) => {
    DICT[code] = Object.assign(DICT[code] || {}, pack.exact || {}, pack.messages || {});
    PLACEHOLDERS[code] = Object.assign(PLACEHOLDERS[code] || {}, pack.exact || {});
  });
  const PATTERNS = Object.fromEntries(Object.entries(EXTRA).map(([code, pack]) => [code, pack.patterns || []]));
  const CJK = /[㐀-鿿]/;
  const EDGE = /^([^\p{L}\p{N}「《“"(（]*)([\s\S]*?)([\s↗›»→…]*)$/u;
  const SEPARATORS = [' · ', '｜', ' | ', '丨'];
  const REGEX = {
    en: [
      [/^AI Editor：已连接 · (\d+) tools$/, 'AI Editor connected · $1 tools'],
      [/^已读 (\d+) \/ (\d+) · 跟练 (\d+) \/ (\d+)$/, 'Read $1/$2 · Practice $3/$4'],
      [/^跟练 (\d+)\/6$/, 'Practice $1/6'],
      [/^版本 (.+)$/, 'Version $1'],
      [/^下载 (.+) 版$/, 'Download $1'],
      [/^(\d+) 个 · ([\d.]+) MB（IndexedDB）$/, '$1 items · $2 MB (IndexedDB)'],
    ],
    th: [
      [/^AI Editor：已连接 · (\d+) tools$/, 'AI Editor เชื่อมต่อแล้ว · $1 เครื่องมือ'],
      [/^已读 (\d+) \/ (\d+) · 跟练 (\d+) \/ (\d+)$/, 'อ่าน $1/$2 · ฝึก $3/$4'],
      [/^跟练 (\d+)\/6$/, 'ฝึก $1/6'],
      [/^版本 (.+)$/, 'เวอร์ชัน $1'],
      [/^下载 (.+) 版$/, 'ดาวน์โหลด $1'],
      [/^(\d+) 个 · ([\d.]+) MB（IndexedDB）$/, '$1 รายการ · $2 MB (IndexedDB)'],
    ],
  };
  Object.entries(REGEX).forEach(([code, rules]) => {
    PATTERNS[code] = [...(PATTERNS[code] || []), ...rules];
  });
  const originals = new WeakMap();
  const attrOriginals = new WeakMap();
  let lang = localStorage.getItem('libtv-replica:lang') || 'zh';

  function lookup(key, depth = 0) {
    if (!key) return null;
    const table = { ...(PLACEHOLDERS[lang] || {}), ...(DICT[lang] || {}) };
    if (table[key]) return table[key];
    for (const [re, rep] of PATTERNS[lang] || []) {
      if (re.test(key)) {
        const out = key.replace(re, rep);
        return (CJK.test(out) && depth < 2 && out !== key && lookup(out, depth + 1)) || out;
      }
    }
    if (key.endsWith('…') && key.length > 12) {
      const stem = key.slice(0, -1);
      const full = Object.keys(table).find((k) => k.startsWith(stem));
      if (full) { const th = table[full]; return th.length > stem.length + 8 ? th.slice(0, stem.length + 8) + '…' : th; }
    }
    if (depth > 2) return null;
    const edge = key.match(EDGE);
    if (edge && (edge[1] || edge[3]) && edge[2] && edge[2] !== key) {
      const core = lookup(edge[2].trim(), depth + 1);
      if (core) return edge[1] + core + edge[3];
    }
    for (const sep of SEPARATORS) {
      if (!key.includes(sep)) continue;
      const parts = key.split(sep);
      const done = parts.map((part) => (CJK.test(part) ? lookup(part.trim(), depth + 1) : part));
      if (done.every((part) => part !== null)) return done.join(sep);
    }
    return null;
  }

  function translate(text) {
    if (lang === 'zh' || !text || !CJK.test(text)) return text;
    const key = text.trim();
    const hit = lookup(key);
    if (!hit) return text;
    return text.match(/^\s*/)[0] + hit + text.match(/\s*$/)[0];
  }
  window.libtvT = translate;

  let writing = false;
  function translateTextNode(node) {
    const current = node.nodeValue;
    const known = originals.get(node);
    if (!known || (current !== known.source && current !== known.shown)) {
      originals.set(node, { source: current, shown: current });
    }
    const entry = originals.get(node);
    const next = lang === 'zh' ? entry.source : translate(entry.source);
    entry.shown = next;
    if (next !== current) { writing = true; node.nodeValue = next; writing = false; }
  }

  const ATTRS = ['placeholder', 'title', 'aria-label'];
  function translateAttrs(el) {
    let store = attrOriginals.get(el);
    if (!store) { store = {}; attrOriginals.set(el, store); }
    ATTRS.forEach((name) => {
      if (!el.hasAttribute(name)) return;
      const current = el.getAttribute(name);
      const known = store[name];
      if (!known || (current !== known.source && current !== known.shown)) store[name] = { source: current, shown: current };
      const next = lang === 'zh' ? store[name].source : translate(store[name].source);
      store[name].shown = next;
      if (next !== current) { writing = true; el.setAttribute(name, next); writing = false; }
    });
  }

  function apply(root = document.body) {
    if (!root) return;
    if (root.nodeType === Node.TEXT_NODE) { translateTextNode(root); return; }
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode: (node) => (node.parentElement?.closest('script,style,#lang-select,[translate=no]')
        ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT),
    });
    const nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    nodes.forEach(translateTextNode);
    if (root.nodeType === Node.ELEMENT_NODE) {
      [root, ...root.querySelectorAll('[placeholder],[title],[aria-label]')].forEach((el) => {
        if (el.matches?.('[placeholder],[title],[aria-label]')) translateAttrs(el);
      });
    }
    document.documentElement.lang = lang === 'zh' ? 'zh-CN' : lang;
  }

  // Native dialogs (confirm / prompt / alert) are not part of the DOM.
  ['confirm', 'prompt', 'alert'].forEach((name) => {
    const native = window[name].bind(window);
    window[name] = (message, ...rest) => native(translate(String(message ?? '')), ...rest);
  });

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
      if (writing || lang === 'zh') return;
      for (const m of mutations) {
        if (m.type === 'characterData') translateTextNode(m.target);
        else if (m.type === 'attributes') translateAttrs(m.target);
        else m.addedNodes.forEach((node) => {
          if (node.nodeType === Node.ELEMENT_NODE || node.nodeType === Node.TEXT_NODE) apply(node);
        });
      }
    });
    observer.observe(document.body, { childList: true, subtree: true, characterData: true,
      attributes: true, attributeFilter: ATTRS });
  });
})();
