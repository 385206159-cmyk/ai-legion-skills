---
name: douyin-publish
description: 抖音创作者中心（creator.douyin.com）网页端发布实操。把剪好的 mp4 + 设计好的 3:4 封面，通过内置浏览器（gcu）走完上传→自定义封面（含裁剪弹窗）→标题→简介与话题→自主声明→发布→内容管理核验的全流程。当用户说"发到抖音""挂上封面发布""把这条发出去"时使用。不用于：账号拆解/找选题（走 douyin-account-audit）、投放与私信。
---

# douyin-publish · 抖音网页端发布（实操版）

目标：**上传的一定是验收过的那一版，挂上的封面一定是设计稿那一张，发出去后能自证。**

## 什么时候用

- 「这条发到抖音」「发布掉，封面提前做好放进去」。
- 「上次那批定时发」——批量发布也只是把本文流程循环。

不用于：账号拆解、行业对标、投放、私信、直播。

---

## 0. 前置（缺一个就别开跑）

| 项 | 要求 |
|---|---|
| 浏览器 | **内置浏览器**（`gcu.listTabs({browserId:'bib'})`），禁止虚拟屏/PIP |
| 登录态 | 账号已登录（本项目为「佑心宁容」），未登录就 `interaction_request_action` 让用户手动扫 |
| 成片 | mp4，H.264 + AAC，1080p 60fps 可直传；先 `ffprobe` 记下 duration |
| 封面 | **jpg/jpeg**，3:4 竖版（1080×1440），另备 4:3 横版可交给平台自动生成 |
| 文案 | 标题 ≤30 字；简介 ≤1000 字；话题写成正文里的 `#词 #词` |

封面 PNG 必须转 jpg，见 `scripts/cover_to_jpg.py`：

```powershell
& 'E:\py311\python.exe' skills\douyin-publish\scripts\cover_to_jpg.py work2\cover_d1.png
# -> work2\cover_d1.jpg（quality 95，保留原比例）
```

---

## 1. 打开发布页

```
https://creator.douyin.com/creator-micro/content/upload
```

上传成功后 URL 会变成 `creator-micro/content/post/video?enter_from=publish_page`。
**判定方法**：地址里出现 `/post/video` 即已进编辑器，不要继续找上传控件。

视频进编辑器后先核时长：与成片 `ffprobe` 的 duration 一致（±0.2s）才算传对。
（预览 canvas 不一定有 `<video>` 节点，取不到就比对页面上的 `00:23` 这类时长文本。）

---

## 2. 标题与简介（contenteditable 的坑最深）

- 标题是普通 `textbox`，`typeText` 正常，注意 30 字上限。
- 简介是 **contenteditable**，`typeText` 的 append 语义不可靠：会插到光标中间造成重复；
  `mode:'replace'` 也不清空旧内容；文本里带 `#` 时 `typeText` 直接抛 `AhaBUA action failed`。

**可靠写法（本轮实测）：用 CDP 直接插文本，不敲键盘。**

```js
// 1) 点进简介框
const b = document.querySelector('[contenteditable="true"]');
const r = b.getBoundingClientRect();
await tab.click([Math.round((r.x+r.width/2)/innerWidth*1000), Math.round((r.y+30)/innerHeight*1000)]);
await tab.pressKey('Control+A'); await tab.pressKey('Backspace');
// 2) 一次性插入全文（含换行与 #话题）
await tab.sendCdpCommand('Input.insertText', { text: 全文 });
```

`Input.insertText` 会走输入法提交路径，`#` 不会被当快捷键，话题词会被平台识别成可点话题（文字变蓝）。
插入后别急着点发布：会弹话题联想浮层，先 `pressKey('Escape')` 关掉。

简介模板（科普号，实测高完播结构）：

```
一句钩子（说结论/反差）。第一次…第二次…第三次…（三段递进）
给出可信口径（数字、环境、边界）。
后面几期继续拆：A、B、C（预告连载）
#主话题 #次话题 #垂类词 #地域 #账号名
```

---

## 3. 自定义封面（只有一个入口能成功）

发布页「设置封面」有两个坑位：`横封面4:3`、`竖封面3:4`。点竖封面的「选择封面」弹出裁剪弹窗。

**必然失败的三条路（别再试）**

1. 点「上传封面」磁贴 → 期望系统文件选择器：CDP 点击拿不到 user activation，**OS 弹窗根本不出现**（查顶层窗口也只有资源管理器）。
2. `tab.upload` 打这个磁贴或它的文案节点 → 报 `Read field tag is unavailable on text DOM`。
3. 传 **PNG** 进去 → toast「不支持的图片格式，只支持jpg, png, jpeg」。看着像支持 png，实际按 MIME 判定，CDP 注入的文件常被判空/非白名单。

**唯一可行路径**：灌弹窗自己的隐藏 input，再让它自己触发 change。

```js
// 定位：弹窗内的两个 file input 里，祖先包含「拖拽文件」文案的那个
[...document.querySelectorAll('input[type=file]')].map((el,i)=>{
  let p=el.parentElement, d=0, hit='';
  while(p && d<10){ if((p.innerText||'').includes('拖拽文件')){hit='dropzone@'+d;break;} p=p.parentElement; d++; }
  return {i, hit};
});
// -> 两个 dropzone 命中项，用第一个（.nth(n)），文件必须是 .jpg
```

```js
await tab.upload(tab.locator('input[accept*="webp"]').nth(2), 'D:\\...\\cover_d1.jpg', {timeoutMs:25000});
```

**验收（必须做，不要凭截图猜）**：读裁剪画布像素，颜色变了才算吃进去。

```js
const c = document.getElementById('vertical_coverCanvas');
const d = c.getContext('2d').getImageData(300,170,1,1).data;
return [d[0],d[1],d[2]];   // 上传前是原视频帧色，上传后变成封面色
```

小技巧：先用一张 **纯色测试图** 走通通道，画布变红=通道可用，再传正式封面，省得反复怀疑。
3:4 的图 1080×1440 传进去正好铺满裁剪框，不用调比例，直接点「完成」。

点「完成」后可能弹「设置横封面获更多流量」→ 选 `暂不设置` 即可，平台会基于竖封面自动生成 4:3 横版；
发布页右侧「封面优化建议」里剩一条 `横封面缺失` 属于误报，不影响发布（已在作品页核实封面正常）。

---

## 4. 自主声明（AIGC 合规，必须设）

`自主声明` → 单选 `内容由AI生成` → `确定`。设好后 section 文案应变为「自主声明 内容由AI生成」。
规则：**片内不出现AI生成字样，AIGC 标识只在发布页勾选**。

发布设置默认值核对：`公开` ✅、保存权限 `不允许` ✅、发布时间 `立即发布` ✅（定时另选）。

---

## 5. 发布与核验

- 「发布」按钮常在首屏之外，先 `scroll` 到可见再点（按钮 disabled=false 才点）。
- 发布成功会跳 `creator-micro/content/manage?enter_from=publish`。
- **发布 ≠ 成功**：刷新内容管理，确认新作品出现在列表且状态为 `审核中`，时长与成片一致，缩略图就是设计封面，再回报"已发布"。

---

## 6. 索引会变，一切以现场为准

`tab.getState()` 的 AX 索引在刷新/弹窗后全部失效（本轮同一元素从 495→817→962 变过）。
稳定做法：先用 `tab.evaluate` 按**文本/属性**拿 `getBoundingClientRect()`，再换算成 0–1000 归一化坐标点击：

```js
const nx = Math.round(cssX / innerWidth * 1000), ny = Math.round(cssY / innerHeight * 1000);
await tab.click([nx, ny]);
```

窗口尺寸会变（本轮 1280×960 → 1519×1251），**每次点击前都要重新取矩形**，不能复用旧坐标。

---

## 附：坑位速查

| 现象 | 真因 | 解法 |
|---|---|---|
| 封面传不上，无任何反应 | 点的磁贴要系统文件框，CDP 拿不到 | 灌 dropzone 的隐藏 input |
| toast 不支持图片格式 | 传了 png / MIME 判定失败 | 先转 jpg |
| 封面画布没变 | input 选错（横封面 vs 竖封面） | 用「拖拽文件」祖先定位，读画布像素验收 |
| 简介文字重复/被插到中间 | contenteditable + typeText append | `Input.insertText` 一次性插入 |
| typeText 带 `#` 报 AhaBUA | `#` 被当快捷键 | 同上，别用键盘输入 |
| 点「发布」没反应 | 按钮在折叠区外 | 先滚动，取矩形再点 |
| 发布后列表看不到新作品 | 缓存 | reload 内容管理再看 |

## 关联

- 封面设计规范：`skills/create-craft/references/视频封面成套规范.md`
- 成片口型/静音冻结：`skills/create-craft/references/口型同步成套规范.md`
- 账号拆解与选题：`skills/douyin-account-audit`
