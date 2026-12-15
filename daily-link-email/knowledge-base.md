# 📚 文章知识库（长期累积）

> 所有处理过的文章完整笔记都沉淀在这里，按日期累积，可检索、可给 AI 当记忆。
> 每天 09:30 处理后自动追加；同链接只会记一次，绝不重复。

## 2026-12-15（今日起自动累积，历史推送文章见 archive.md 链接）

### 超节点：大禹2.0 Scale-Up互联方案浅析——51.2T交换芯片下，GPU如何组网？
- 📅 2026-12-15
- 🔗 https://mp.weixin.qq.com/s/GQMdEE4eLejZOcXgJ_G8zQ
- 💡 **核心**：大禹2.0用分层交换组网，Scale-Up域可从64卡扩到千卡
- ▍**要点**：
  - 1. 大禹2.0整机柜44U分区：41–44U放S0/BS0交换机，1–4U与37–40U为Power Shelf供电区，中间5–36U共32U留给计算与交换，Switch Tray居中、Compute Tray上下对称；柜内一律用Cable Tray铜缆电互联，柜外按距离选DAC/AEC/LPO/AOC/光模块，SI需满足112Gbps并向下兼容56Gbps，单Tray最长线长建议不超过1.2m。
  - 2. 规范对Scale-Up交换的要求：建议支持25.6T及以上交换容量，PCIe架构交换层建议144 lane以上通道；若走以太网Scale-Up协议，必须同时兼容消息语义与内存语义，兼顾Size>2KB的大数据与<2KB的小数据传输，才能覆盖训练与推理全场景。
  - 3. 单柜64卡是可量产的密度基线：16个计算Tray（每Tray 4GPU+1CPU，占16U）配4颗51.2T交换芯片，每芯片128个400G端口，每颗GPU用2×400G接每颗芯片，合计4×2×400G=3.2Tbps单向（双向800GB/s）；Cable Tray铜缆总量为32lane×2(RX+TX)×64=4096条差分对。
  - 4. 单柜128卡则复杂度陡增：受32U限制改用Host+GPU Box分离，划成8U交换Tray+8U Host Tray+16U GPU Tray，Host与GPU Box按1:2配比、单GPU Tray装8卡，用8颗51.2T、每GPU 8×400G凑够3.2Tbps，但铜缆达8192条差分对，远超英伟达GB300 NVL72的5184条，必须重新设计线槽以免挤占Busbar供电与液冷流道，还要用高精度连接器和PCB补偿对抗串扰与衰减。
  - 5. 双柜128卡用空间换灵活性：每柜回到64卡、4096条差分对，交换芯片1:1扇出并柜，一半端口（64×400G）接柜内GPU，另一半按32×800G从前面板出跨框。方案一“双框Switch”只开发一种Tray但芯片贵、跨框要两次转发增加时延；方案二“Switch+Retimer混合”多投一款Retimer托盘，却能做到跨柜单跳、时延与单柜持平，实际部署成本更低。
  - 6. 千卡靠两级Leaf-Spine：柜内8个交换Tray各出32×800G、构成8个互不耦合的交换平面并充当Leaf，跨柜二级交换机充当Spine；以1024卡为例需16个64卡机柜，二级交换机提供64×800G、每柜用4×800G接入，每平面配8台、8个平面共需64台二级交换机，代价是时延控制、多路径哈希不均与运维复杂度上升。未来随单通道向224Gbps演进，大禹3.0将探索正交架构+Cable Tray与NPO近封装光学。
- ✅ **值得学**：评估超节点别只看单卡算力，要算差分对数量、跨柜跳数与每Tbps落地成本。
- 📖 **深入解读**：把超节点想成一栈房子：GPU是住户，交换芯片是电梯，Cable Tray就是电梯井里的钢缆。大禹2.0把44U机柜切成三段——上下供电、中间32U放计算和交换，柜内只用铜缆（Cable Tray）省钱又稳，出柜才换光。用主流51.2T交换芯片配每卡双向800GB/s，单柜塞64卡最舒服：4颗芯片、4096条差分对，工程上能量产。想塞128卡，就得把Host和GPU Box拆开，铜缆暴涨到8192条，比英伟达GB300 NVL72的5184条还多，线槽、供电、液冷全被挤，信号串扰也扛不住。于是双柜并柜更划算：每柜回到64卡，交换芯片一半端口接本柜、一半按32×800G出前面板跨柜，用Switch+Retimer方案还能保持单跳时延。再大就用Leaf-Spine两级交换，1024卡要16柜加64台二级交换机。核心矛盾始终是：算力密度越高，工程落地越难。
- 🖼 **文中图片**（原文）：
  - https://mmbiz.qpic.cn/mmbiz_png/wkFXWcD79d5tyawmFdcJ6uHfibdrblib0NDm7MxtWpmWzdyPQnTIOnUOv71oNiaicEDlLQkfxlOnx4roecq1SibkYEicRIcCuMleotI4ES73TUpLo/640?wx_fmt=png&from=appmsg
  - https://mmbiz.qpic.cn/sz_mmbiz_jpg/wkFXWcD79d450V2wmNNG3u4h6hmc7yPCYvavVF5AO4wZuFbCCkRWc6AYTMMNowVHBvIVE9DLIhQWjqlyWJkJHlgDpspsomdAcTeY2gC8bo8/640?wx_fmt=jpeg
  - https://mmbiz.qpic.cn/sz_mmbiz_jpg/wkFXWcD79d4retayUzL2kibRvrFZHnjhOg2ibNCurPCia0AActgOBo6scJ5QVX94SrOiatbcpqXtBsq0zorWQvhE6tHOuKtm8CCAfW1f3tbOEia4/640?wx_fmt=jpeg
  - https://mmbiz.qpic.cn/mmbiz_png/wkFXWcD79d53wfhpTU4yAs93lVKW01LJIjVPXnLFoichsNI18yib9bfd1iciczIkaYU96IEKlLAbwBicTbV5fI25vCfUuicspys61icNgu7vZGTzm0/640?wx_fmt=png&from=appmsg

### 看懂 Scale Up、Scale Out 和各家KV Cache硬件方案
- 📅 2026-12-15
- 🔗 https://mp.weixin.qq.com/s/upQiKAn2VPPxkp1OqcY4uQ
- 💡 **核心**：KV Cache 扩容要分清近端互连与共享池，容量与通路是两件事
- ▍**要点**：
  - 1. Scale Up 是把需要紧密协作的 GPU 接进同一个高速互连域（可跨机箱，如 NVIDIA GB200 NVL72 用 NVLink 交换机把 18 个计算托盘上的 72 颗 GPU 连成一域，本质是超节点）；Scale Out 是用网络连接更多节点或超节点，可加算力接更多请求，也可加共享内存/存储复用同一份前缀 KV，但前提是推理引擎能识别可复用前缀并跨节点搬运。
  - 2. 全文最关键的判据：更换互连芯片只是改善通路，接入 DRAM 或 SSD 才是真正增加容量。即便硬件能访问对端 HBM（如 UALink I/O Die 方案，封装内 UCIe + 封装外 UALink 两段通路，200G 单 lane 约 25 GB/s、64 MB 约 2.56 ms），推理引擎仍要知道 KV 在哪张卡、何时读，不能把整个域的显存当本地 HBM 用。
  - 3. 近端分层方案各有侧重：普通 PCIe 服务器把冷 KV 卸载到主机 DRAM（PCIe 5.0 ×16 上限 63 GB/s，64 MB 约 1.02 ms）；三星 CMM-D 用 CXL 2.0 ×8 组内存池扩主机 DRAM（31.5 GB/s，约 2.03 ms），扩的不是 HBM；中移 MPU 提案把可搬运数据的管理节点接进 GPU 的 Scale Up 域，用 DMA 预取温 KV；阿里磐久 UMX 把 HBM、主机 DRAM、远端内存、共享存储组织成多层，让容量层不必跟着 GPU 卡数一起扩；HBF 高带宽闪存用先进封装贴近加速器，一代单栈读带宽示例 1600 GB/s（约 0.040 ms），但仍属仿真原型。
  - 4. 共享池方案解决跨节点复用：中科曙光 FN Neo 是集中式全闪，开放块/文件/键值三类接口（键值是定位数据，不是注意力的 K、V），单阵列峰值 160 GB/s；华为 ASU 双接入（昇腾走灵衢 UB，第三方 GPU 走以太网），OceanStor M900 把共享 SSD 接到超节点灵衢互连，NPU 可一跳访问，厂商给的 60 μs 是访问时延、40 TB/s 是集群聚合带宽；NVIDIA CMX 路径为计算节点→Spectrum-X 以太网(RoCE)→BlueField-4→NVMe SSD，800GbE 示例 100 GB/s（约 0.64 ms）；月之暗面 Mooncake 不卖硬件，直接用集群已有的 DRAM、SSD 和网卡经 RDMA 组池（400GbE 示例 50 GB/s，约 1.28 ms）。
  - 5. MiniMax MFlashKV 是最激进的一档：2026 年 12 月 7 日开源 NVMe 读写引擎，Decode 阶段也能按需从 SSD 取回历史 KV——M4 的稀疏注意力提前两个模型层确定要用的块，命中 HBM 直接用，未命中才异步读，每个缺失块一次 4 KiB 读取，等待期间加速器继续算别的；远端属 Scale Out（NVMe 是盘侧协议、RoCEv2 是跨节点协议，CPU 不必逐笔搬运），另有昇腾 950DT 经 UDMA 的本机方案。实测口径下每输出 Token 耗时可与全 HBM 持平，吞吐是 Janus 预取方案的 1.5～1.8 倍、延时低 48%～52%，而官方说的约 99.4% 降幅比的是每 GB 介质成本，不是整套推理成本。
  - 6. 读这类方案要警惕数字口径：多数厂商只给线速或聚合值（如 800GbE、40 TB/s、60 μs），不能直接换算成单条 64 MB KV 的回载耗时，不同层的带宽也不能相加；中移 MPU、华为 ASU、磐久 UMX 等甚至没有可换算的公开链路数据，HBF 与 UALink I/O Die 仍处原型或 IP 互通阶段，白皮书不等于可装机产品。
- ✅ **值得学**：评估 KV 方案先问三件事：容量加在哪一层、走什么链路、能否提前预取，别把不同层的带宽数字混算。
- 📖 **深入解读**：大模型把算过的 K、V 留在显存里省得重算，这就是 KV Cache；上下文一长、并发一高，HBM 就装不下，只能往主机内存、CXL 池或 SSD 搬。往外放有两条路：Scale Up 把要紧密协作的 GPU 接进同一高速域，如 GB200 NVL72 用 NVLink 把 18 个托盘的 72 颗 GPU 连成一域；Scale Out 用以太网连多个节点共享前缀 KV。判断方案只需一句：换互连芯片是修宽路，插上 DRAM/SSD 才真多出容量。近端有 PCIe 卸载 63GB/s、三星 CXL 31.5GB/s、阿里 UMX 分层；远端有曙光 FN Neo、华为 M900、英伟达 CMX、Mooncake。MiniMax MFlashKV 让 Decode 直接从 SSD 按 4KiB 异步取块，吞吐达预取方案 1.5～1.8 倍。
- 🖼 **文中图片**（原文）：
  - https://mmbiz.qpic.cn/mmbiz_png/XhDPdQHICziaBxV9h9KNthXVDm9LLicFvRicaxba2frpzWpyx5R4veORJRxcNf5frZy0UynH0jcowVsvoxg4ibEE7RmjHCjdW3eOl2LbvzibNjvE/640?wx_fmt=png&from=appmsg
  - https://mmbiz.qpic.cn/mmbiz_png/XhDPdQHICzjHdqgiaOBicOqUxl13V69fTSnhEib4BGcdltgHNI0f3aOib1KNwlcFp2cANv2Ym8ibDiaHBhiagQrSUd2TkDZEFmaanPJofgoIQWJGvY/640?wx_fmt=png&from=appmsg
  - https://mmbiz.qpic.cn/sz_mmbiz_png/XhDPdQHICzhm74Y0ahQmNK4djBQez4jAbWqCBSy2PucgicUWUI2pNLteZIVnIW6x7ESS3yyvdK75cxUchM4WN7CTdWcx6bcFP4Ixic92lu5bY/640?wx_fmt=png&from=appmsg
  - https://mmbiz.qpic.cn/mmbiz_png/XhDPdQHICziazvGwvmW5svCtJlSvzMhtlntgKqiaYR6KOSOLdTMXx7qX5rwTG8qGQhVu2fbVEshrsOmiaYUp2qTzO4QVJLfAIm3gkWfYgMr9NI/640?wx_fmt=png&from=appmsg

### https://mp.weixin.qq.com/s/1-_CWmu7M-s-yxpmbEZxbg
- 📅 2026-12-15
- 🔗 https://mp.weixin.qq.com/s/1-_CWmu7M-s-yxpmbEZxbg
- 💡 **核心**：**正文抓取为空**，仅得微信页面按钮文字，**无实质内容**
- ▍**要点**：
  - 1. 抓到的文字全是微信文章页的**交互控件文案**："视频""小程序""赞，轻点两下取消赞""在看，轻点两下取消在看"，属于**页面模板骨架**，与作者写了什么无关
  - 2. 正文位置只剩**孤立标点**（"：""，""。"），说明原文文字节点被**JS动态渲染**或**反爬校验**拦截，未随HTML一起返回
  - 3. 唯一可用线索是标题字段那串链接 **mp.weixin.qq.com/s/1-_CWmu7M-s-yxpmbEZxbg**，该URL**不含任何主题、行业或数据信息**，无法反推文章内容
  - 4. 微信公众号文章普遍采用**动态加载+登录态校验**，普通抓取器只能拿到静态外壳；需带 **User-Agent**、**Cookie** 或走**无头浏览器渲染**才能取到正文
  - 5. 结论：本材料**不具备可分析价值**，任何基于它生成的观点、数字、术语都属**凭空编造**，宁可标注"未读到"也不要输出假摘要
  - 6. 补救路径：**手动打开并复制正文**、改用**新榜/搜狗微信**等聚合入口，或提供**文章标题关键词**重新检索后再做笔记
- ✅ **值得学**：**空正文别硬编摘要**：换渲染方式或手动取文，确认内容后再做分析。
- 📖 **深入解读**：这次抓下来的东西，就像只拍了**书的封面**，翻开内页却全是空白。返回的文字全是微信文章页自带的**按钮和提示语**——"视频""小程序""点赞""在看"，这些属于**页面模板**，每篇公众号文章都有，跟作者写了什么毫无关系。中间那些孤零零的冒号、逗号、句号，是正文被剥掉后剩下的**标点骨架**，通常意味着内容靠 **JavaScript 动态渲染**或存在**反爬校验**。手里唯一的线索是那串链接，它**不含任何主题信息**。为什么这事重要：如果硬要"总结"，就只能**编造数字和术语**，产出看着专业却完全错误的笔记，风险远大于承认没读到。正确做法是**手动打开复制正文**，或补上 **UA/Cookie** 用渲染引擎重抓，再重新分析。

### 超节点：大禹2.0 Scale-Up互联方案浅析——51.2T交换芯片下，GPU如何组网？
- 📅 2026-12-15
- 🔗 https://mp.weixin.qq.com/s/GQMdEE4eLejZOcXgJ_G8zQ?scene=1&click_id=790078519
- 💡 **核心**：**51.2T交换芯片**决定超节点GPU**组网规模**
- ▍**要点**：
  - 1. 大禹2.0整机柜总高**44U**分区：41–44U放S0/BS0交换机，1–4U与37–40U为Power Shelf供电区，5–36U为计算交换区（Switch Tray居中、Compute Tray上下对称）；互联采用内外分级——柜内用**Cable Tray电互联**压成本保稳定，柜外按距离选**DAC/AEC/LPO/AOC/光模块**。
  - 2. 工程规范硬指标：Cable Tray分列Busbar两侧、竖向覆盖半区GPU与交换端口，SI需满足**112Gbps**并向下兼容56Gbps，单Tray最长线长建议**≤1.2m**；Scale-Up交换芯片建议**≥25.6T**，PCIe架构需**≥144 lane**，以太协议要同时兼容**消息语义与内存语义**，兼顾大（>2KB）小（<2KB）包。
  - 3. 单柜64卡是可量产基线：16个计算Tray（4GPU+1CPU，占16U）配**4颗51.2T**，每芯片128个400G端口，每GPU对每芯片用2×400G，合计4×2×400G=**3.2Tbps单向（双向800GB/s）**；铜缆总量32lane×2×64=**4096条差分对**，布线密度可控。
  - 4. 单柜128卡代价陡增：32U空间只能拆成8U交换+8U Host+16U GPU Tray，Host与GPU Box按**1:2**、单Tray 8卡，需**8颗51.2T**、每GPU 8×400G；差分对翻倍到**8192条**，超过英伟达GB300 NVL72的**5184条**，线槽会挤占Busbar供电与液冷流道，板内串扰衰减也需高精度连接器与PCB补偿。
  - 5. 双柜128卡用空间换灵活性：每柜回到64卡、4096条差分对，交换芯片**1:1扇出**并柜，另一半端口按**32×800G**出前面板跨柜；方案一双Switch（只开发一种Tray，但跨框两次转发、时延高、芯片贵），方案二**Switch+Retimer**（多投一款Retimer托盘，跨柜仍单跳、时延与单柜持平，实际部署成本更低）。
  - 6. 多柜走**Leaf-Spine两级交换**：柜内Tray做Leaf、跨柜二级交换机做Spine，8个交换平面互不耦合；1024卡需**16个64卡机柜**，每柜4×800G上联，每平面配8台二级交换机、共**64台**；未来单通道演进到**224Gbps**，大禹3.0将探索**正交架构+Cable Tray**与**NPO近封装光学**。
- ✅ **值得学**：评估超节点别只看单卡算力，要算差分对数量、跨柜跳数与每bit成本。
- 📖 **深入解读**：超节点比的不是单卡多快，而是几百张GPU能不能像一台机器那样说话。大禹2.0的做法是：柜内用**Cable Tray铜缆**直连（便宜、稳、SI好控），柜外再按距离挑DAC/AEC/LPO/光模块。以**51.2T交换芯片**、GPU**双向800GB/s**为基准，单柜64卡只需4颗芯片、**4096条差分对**，这是能量产的密度基线；硬塞128卡就要8颗芯片、**8192条线**，比GB300 NVL72的5184条更密，线槽、供电和液冷流道都吃紧。于是退一步做**双柜128卡**：每柜回到64卡，跨柜走32×800G，并用**Switch+Retimer**保住单跳低时延。再往上靠**Leaf-Spine两级交换**，1024卡需16柜加64台二级交换机。
- 🖼 **文中图片**（原文）：
  - https://mmbiz.qpic.cn/mmbiz_png/wkFXWcD79d5tyawmFdcJ6uHfibdrblib0NDm7MxtWpmWzdyPQnTIOnUOv71oNiaicEDlLQkfxlOnx4roecq1SibkYEicRIcCuMleotI4ES73TUpLo/640?wx_fmt=png&from=appmsg
  - https://mmbiz.qpic.cn/sz_mmbiz_jpg/wkFXWcD79d450V2wmNNG3u4h6hmc7yPCYvavVF5AO4wZuFbCCkRWc6AYTMMNowVHBvIVE9DLIhQWjqlyWJkJHlgDpspsomdAcTeY2gC8bo8/640?wx_fmt=jpeg
  - https://mmbiz.qpic.cn/sz_mmbiz_jpg/wkFXWcD79d4retayUzL2kibRvrFZHnjhOg2ibNCurPCia0AActgOBo6scJ5QVX94SrOiatbcpqXtBsq0zorWQvhE6tHOuKtm8CCAfW1f3tbOEia4/640?wx_fmt=jpeg
  - https://mmbiz.qpic.cn/mmbiz_png/wkFXWcD79d53wfhpTU4yAs93lVKW01LJIjVPXnLFoichsNI18yib9bfd1iciczIkaYU96IEKlLAbwBicTbV5fI25vCfUuicspys61icNgu7vZGTzm0/640?wx_fmt=png&from=appmsg

