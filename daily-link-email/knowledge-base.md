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

### PCIe从0到1系列（一）：架构与术语
- 📅 2026-12-15
- 🔗 https://mp.weixin.qq.com/s/ni1NoNXRc8Vzfhz9EKeh6A
- 💡 **核心**：**点对点串行链路**+**三层分工**，让PCIe又跑得快又不丢包
- ▍**要点**：
  - 1. 共享总线有三笔开销：**仲裁**不产生数据却占时间、时钟要迁就最慢设备（**木桶效应**）、并行线必须**等长**否则出现皮秒级**偏斜(skew)**；所以PCI从**33MHz**到**66MHz**、PCI-X到**133MHz**之后基本走不动了。
  - 2. PCIe不是把并行做得更好，而是**缩小问题规模**：每方向只留一对**差分线**，把“32根线对齐”降级为“两根线对齐”，约束少两个数量级；**差分**还能抵消共模噪声，所以摆幅压到几百毫伏仍稳定，链路变成**点对点全双工**、无需仲裁。
  - 3. 带宽要扣编码开销：**8b/10b**等于打八折，**128b/130b**开销仅约**1.5%**，因此**Gen3**的“翻倍”靠换编码比提频率贡献更大；**Gen5**为**32GT/s**，单Lane约**3.94GB/s**、x16约**63GB/s**，但这是理论值，实际受**MPS**、读写比例与缓存命中影响。
  - 4. 独占链路的代价是线数随设备线性增长，只能搭成**树形拓扑**：**RC**在CPU内部，负责把物理地址翻译成**TLP**并**枚举**设备（**BDF**：Bus 8位/Device 5位/Function 3位）；**EP**是真正的数据收发方，但**不能主动发起配置访问**；**Switch**对内存事务按**地址窗口**转发、对配置事务按**总线号**转发，对软件完全透明。
  - 5. 可靠性拆成三道工序：**事务层**产出**TLP**（命令类型、目标地址或BDF、长度、发起者BDF与**Tag**，可选**32位ECRC**做端到端校验）；**链路层**前加**12位序列号**（最多**4095**个未确认TLP，到顶必须等Ack）、后加**32位LCRC**，失败或超时从**Replay Buffer**重发，属**逐跳**机制；**物理层**负责分帧、字节拆分、**加扰**、编码、串行化，并用**LTSSM**状态机（Detect→Polling→Configuration→**L0**，恶化退回**Recovery**）协商速率与Lane数。
  - 6. 一次**4KB**写入不会一次发出：按常见**MPS=128或256字节**切成**16~32个TLP**；以256字节载荷为例，**16B Header**+**2B序列号**+**4B LCRC**+约**4B帧**再加**1.5%**编码开销，协议开销约**10%**，把MPS提到**512/1024**能明显摊薄。
- ✅ **值得学**：看PCIe带宽别只盯**GT/s**：先扣**编码开销**，再查**MPS**大小和上层是否攒够请求。
- 📖 **深入解读**：把**4KB**数据从自研芯片搬进主机内存，驱动只需填源地址、目的地址、长度，再写一个**doorbell**，剩下全是硬件的活。**PCI**时代所有设备挤在同一组并行线上：要先抢着说（**仲裁**），时钟得迁就最慢的那个，**32根线**还必须等长，差几毫米就是皮秒级**偏斜**，频率一高就崩。PCIe改成每方向一对**差分线**，把“32根对齐”缩成“两根对齐”，顺带抵消共模噪声，才敢一路跑到**Gen5**的**32GT/s**；代价是线数暴涨，只能用**RC**、**Switch**、**EP**搭成树形拓扑。数据在路上则分三层管：**事务层**写单据**TLP**，**链路层**加序列号与**LCRC**保这一跳不出错，**物理层**把比特变成电平。发送时一层层往里加，接收时一层层往外剥，这种**解耦**正是PCIe能从Gen1演进到Gen6的原因。
- 🖼 **文中图片**（原文）：
  - https://mmbiz.qpic.cn/mmbiz_png/4O9ciaNKw9nYb9phLkQo1PY4T83tiavgWticckmoPcEfBXICo1ibhOeL2Ycpn4vX8VUowbJric1ROjsbrUy9iaaxuqWJObFQW4umPD7oNGEvW4014/640?wx_fmt=png
  - https://mmbiz.qpic.cn/mmbiz_png/4O9ciaNKw9nYupXFfpfM9SGAnRMa3eXxVcUrN9iaDAicewJLurq3xhRlFPianGOng7bHZkRF8cSJr2vtfCgRbwrDYCWvibH2giaGibUFucOWkAxVFI/640?wx_fmt=png
  - https://mmbiz.qpic.cn/mmbiz_png/4O9ciaNKw9nZ9QYPbrX0qibSW4Eu0Tp8fX2pUWK4QeQkple8OXehu56bk3XCXcUTtcnMriaenCeVxuE1ic6P0UDUTviblwicC6ENzciaCCfX0Ge9do/640?wx_fmt=png
  - https://mmbiz.qpic.cn/mmbiz_png/4O9ciaNKw9nbZUoDjMP5OoibM4P55ZdsGamVtHgpNfpKHJHNd0icCqibKkEIpN8WI26j9GgdmpLFkmCRdjiafJDuppThntib26at7Tm7picZ9MqFJk/640?wx_fmt=png

### PCIe从0到1系列（二）：事务层与TLP
- 📅 2026-12-15
- 🔗 https://mp.weixin.qq.com/s/jQQDKd6-6TwSMYd55SaGAA
- 💡 **核心**：**拆包**换吞吐，TLP每个字段都是设计**欠条**
- ▍**要点**：
  - 1. 为什么必须做成包：老PCI一次读要占住总线约**3 µs**，这段时间**带宽为零**且等待时长由Target决定；PCIe把读拆成**请求+完成**两笔，单次延迟变长（一次往返变两次），但空档被别人的包填满，本质是**用延迟换吞吐**。
  - 2. 拆开后必须补三笔账：**Tag**记账（**5位=32笔在飞**，扩到8位=**256笔**，NVMe高队列深度下常因号不够而非带宽不够卡住）、**Requester ID**回程（完成包里没有地址）、**Attr**排序许可（NS省snoop、RO让读越过写、IDO按发起者分流）。
  - 3. 四段结构与两个数字：**Prefix**可选1DW、**Header固定3/4DW**（Switch看第一个DW就能**边收边转发**，是低延迟的物理基础）、Payload 0~1024DW、**ECRC** 1DW；Length共10位，全0表示1024DW=**4096字节=页大小**，所以满长度请求天然**不跨4KB边界**。
  - 4. 第一个DW是8位操作码：前3位**Fmt**说结构、后5位**Type**说语义，Type高两位分三区（**10消息 / 01完成与原子 / 00内存IO配置**）；**TC只是标签不是优先级**，真正先后由VC映射与仲裁决定，未映射的TC应判**Malformed**；**EP=1**允许明知数据已坏仍照发，让错误在使用层暴露而非在源头蒸发成超时。
  - 5. Posted与Non-Posted只有一条分界：发完要不要等回执。**内存写、消息是Posted**，可靠性交给链路层重传，所以写能跑满带宽、读往往跑不满；**IO写与配置写例外必须等**，因为它们改的是总线号/BAR这类**地址解释规则**；**Posted可越过Non-Posted是防死锁底线**，RO放宽的只是同类事务之间的顺序。
  - 6. 落地细节：内存地址最低两位恒为00，字节粒度靠**BE**（Length=1可非连续如1001b，Length>1必须连续，**bit3对应最高字节**故“前3字节”是1110b）；配置事务用**BDF**代替地址，Type 0说“就是你”、Type 1说“往下转”，Switch每个桥只记**Pri/Sec/Sub三个数**就够转发整棵树；完成包按**RCB=64/128字节**（一条缓存行）拆分，**Byte Count必须单调递减**（256→128），**CRS是“稍后再试”不是错误**；消息包头固定4DW、永远Posted，路由看**Type低3位**。
- ✅ **值得学**：抓包先按**Type高两位**定大类，再查**Length×4是否超MPS**与**BE连续性**。
- 📖 **深入解读**：想象一条老PCI总线像单车道窄路：一辆车去取货，整条路被堵**3 µs**，别人只能干等，而且等多久取决于对方。PCIe改成寄快递：先下单（**读请求**），路立刻空出来让别的车用，货好了再单独送回（**完成报文**）。一拆开就冒出三个麻烦：回来的货是谁的？→**Tag**；往哪送？→**Requester ID**；能不能插队？→**Attr**。所以TLP那八个字段不是编码表，而是“拆包”这个决定的**欠条**。包头固定**3/4DW**让交换机边收边转发，长度上限**1024DW**正好等于一页**4KB**，于是天然不跨页。看懂这层因果，抓包调试时才知道该盯哪个字段。
- 🖼 **文中图片**（原文）：
  - https://mmbiz.qpic.cn/mmbiz_png/4O9ciaNKw9nYsMnEzlImGyfb2psXKiboCHTEaMvqTibicOjVCeRYficWF6daDj0Gn2wWulQ1bUvP6dEMTcvFDYIibv7vwBGmACdWibhEdm9HmTdXfc/640?wx_fmt=png
  - https://mmbiz.qpic.cn/sz_mmbiz_png/4O9ciaNKw9nYX1Vsgicrx1j3vdGaZJnFmsybB2PiccWUpGh6TSh0glrHh1Qqxy1JWWyZjib7wOAwjHux9Yy4P9GfoyA56Bm0erumeVibFibKwRbjw/640?wx_fmt=png
  - https://mmbiz.qpic.cn/mmbiz_png/4O9ciaNKw9nZIkSibTYH7J9jpInGr1LcohYziapOBlUyjEqJR9foluuoOU5Jc3Yiac7YOhID1w7AfKIBsSECjnKMsJQicdr4WYGgAVBa0xPq4dvg/640?wx_fmt=png
  - https://mmbiz.qpic.cn/sz_mmbiz_png/4O9ciaNKw9nZDTibcnKh5Rf15256y90XtDGtTBJcDryoqkdPNjVSibiclNEPShMm0icXjjfVt9bBvsnRokIdkh4KL8hnx1xdcIO1xJb0edxCm6F4/640?wx_fmt=png

### PCIe从0到1系列（三）：数据链路层与可靠传输
- 📅 2026-12-15
- 🔗 https://mp.weixin.qq.com/s/UjNSbCm2pTN5xJeOOxHTdw
- 💡 **核心**：PCIe链路层靠**逐跳LCRC+重传**拦住误码
- ▍**要点**：
  - 1. **ECRC**只管端到端：中间每台**Switch**原样转发不校验，坏包一路传到最终收件人才发现，只知道'错了'不知道'哪一段错'。数据链路层的解法是把端到端切成**逐跳**——一次4KB写从CPU到SSD经三段链路，就变成**三次独立的可靠性事务**，错误在最近一跳被吸收。
  - 2. 每跳加**6字节**：TLP前2字节**序号**（12位有效，0~4095循环，高4位保留填0）+后4字节**LCRC**。LCRC覆盖范围包含序号，所以硬件必须**先分配NTS、写序号、再算CRC**，不能算完回头贴号。开销占比：4KB包**0.15%**、256B包**2.3%**、16B包**37%**——固定成本摊不薄。
  - 3. 这32位CRC在硬件上不便宜：Gen4 x16单向**32GB/s**、内核500MHz意味着每周期要算完**512 bit**，经典逐位LFSR差512倍不可用，实际用**并行CRC**把512 bit按GF(2)矩阵展开成XOR树一次折叠，约**上万门**组合逻辑且必须在关键路径上活着。
  - 4. 序号是一本**环形账本**：发送端NTS、接收端NRS各自回绕，比较必须按**模4096**算差值（diff<2048才算在前），直接比大小会在回绕后疯狂重传。另一处易记反：**AckNak_Seq_Num**是'下一个期望收到的号'，收到5号要回**Ack=6**，回成5会让每包都重发、吞吐腰斩还不报错。
  - 5. **12位序号远够用**：32GB/s×**150ns**往返≈**4.8KB**在途数据，256B包只有约19个，与4096差两个数量级；真正受限的是**Replay Buffer**的SRAM面积，实际窗口只有几十包（几KB~几十KB），规范只让用**半个序号空间**留一半做新旧区分。
  - 6. 一个坏包连累一串：接收端**先验LCRC再看序号**，S>NRS判缺口就丢弃回Nak，不做选择性重传（省面积、保PCIe同TC强序语义）；**NAK_SCHEDULED**保证一个缺口只发一次Nak防Nak风暴；**AckNak_LATENCY_TIMER必须严格小于Replay Timer**，否则会出现'零误码但吞吐减半'；**REPLAY_NUM只有2位**，最多重传3次即判链路坏、报**DL_Down**让物理层重训。
- ✅ **值得学**：遇到'零误码却吞吐减半'的链路，先查两个定时器的大小关系和**Ack序号语义**。
- 📖 **深入解读**：把一次写想象成快递：数据从CPU送到SSD要过好几道**Switch**关卡。端到端的**ECRC**相当于收件人拆包才发现货压坏了，但只知道'坏了'，不知道是哪一段路出的事，只能整单作废。PCIe**数据链路层**的思路是每过一道关卡就当场清点：每包前面贴2字节**序号**、后面贴4字节**LCRC**，谁发谁算、谁收谁验，坏了就地重发，错误被关在这一跳里，传不到下游。代价是每包固定**6字节**开销（小包很贵）和每跳都要存一份重传副本。又因为PCIe要求**按序交付**，中间丢一个包，后面已经完好到达的包也得跟着重发一遍——用富余的带宽换来接收端只记一个计数器的简单。所以调优时**MPS**别一味开大，且**AckNak_LATENCY_TIMER**必须小于**Replay Timer**，否则会得'零误码但吞吐腰斩'的怪病。
- 🖼 **文中图片**（原文）：
  - https://mmbiz.qpic.cn/sz_mmbiz_png/4O9ciaNKw9nYROMxM3A2V7YoNWTqpLQDFQoNqtzs5lmFzf88jic9DtDc3qkThcNZ28h9TQTyuORztDfJAmibP1upDOEtaL1ZGEhqsQP0qiaNXZw/640?wx_fmt=png
  - https://mmbiz.qpic.cn/sz_mmbiz_png/4O9ciaNKw9na38uKkC0QW1WpkTlKjDZcMC4YOqHznGic4OOkde5f0YgpAdia3lt90hSnH1C1NQic4hfe0x5ssYJek0JmP2kjoicPVFHF3IvTdooM/640?wx_fmt=png
  - https://mmbiz.qpic.cn/sz_mmbiz_png/4O9ciaNKw9nZbfOd5FxVXdZPc8y33HsGUREoLVg3uuzdsZugDyeYKouSial7fSGVrndX9G4mz8lphHxJQZorz7riaDsNExUpecqW8Ljovic5WlA/640?wx_fmt=png
  - https://mmbiz.qpic.cn/mmbiz_png/4O9ciaNKw9nZyTPfAXpFXfYL11KxHibBBFmM2MzeicAKK9xcUT7a7sFU304ibClammicdSBr0ObdSsXKo6c9nicgZiaIv0OYZp6ae6Iqd4C4KTrDvg/640?wx_fmt=png

### PCIe从0到1系列（四）：物理层—从比特到差分信号
- 📅 2026-12-15
- 🔗 https://mp.weixin.qq.com/s/EuIMd7RU1dTy-EAAM2ql7A
- 💡 **核心**：物理层把字节变成**差分电压**，靠编码、加扰与**均衡**保真
- ▍**要点**：
  - 1. 物理层职责是三件事：**翻译**（并行字节→串行比特→电压）、**保序**（字节摊到多条Lane再按原序拼回）、**谈判**（链路训练）。真实芯片里它分两块：**PCS**是纯数字逻辑（组帧、条带化、加扰、编码、训练状态机，可写RTL仿真），**PMA**是模拟硬核（SerDes、PLL、CDR、驱动器），中间靠**PIPE**接口相连——这就是仿真里看得到状态机在跳、却抓不到**TS1**串行波形的原因，抓它得上示波器。
  - 2. **GT/s**是符号率不是比特率：Gen3的**8 GT/s**每Lane有效带宽只有约**985 MB/s**。Gen1/2用**8b/10b**，**20%**带宽花在编码上；Gen3换成**128b/130b**，开销从20%掉到**1.5%**，叠加线速5→8，带宽从**500 MB/s**涨到**985 MB/s**（近一倍而非60%）；Gen4/5的16、32 GT/s只是继续拉线速，编码没变。
  - 3. 无论标称几代，上电后一定先在**2.5 GT/s**建链：它的奈奎斯特频率只有**1.25 GHz**，几乎任何PCB走线和连接器都能通过；而**32 GT/s**对应**16 GHz**，同样走线可能衰减**30 dB**以上，信号只剩噪声。所以必须逐级爬速、每爬一级重新验证，爬不上就停在能跑的那一级——这正是现场常见'标称Gen5实跑Gen3'的根源。
  - 4. 发送端五道工序：①组帧（STP/END标边界）②条带化（第N个字节走第**N mod 4**条Lane，带宽随Lane数线性叠加）③加扰（**16位LFSR**，多项式x¹⁶+x⁵+x⁴+1，逐位异或）④编码⑤并串转换。前四步在PCS、第五步在PMA。空闲时也必须发东西当**心跳**，否则接收端PLL会漂走锁不住。TS1/TS2首符号**COM**、**EIEOS**、128b/130b块头故意不加扰——凡是用来建立同步的东西都不能被加扰。
  - 5. 接收端是发送端的镜像：解码→解扰→去偏斜→反条带化，还要对付三个额外难题：**CDR**从数据流抠时钟、允许**±300 ppm**偏差（跑一秒就差30万个周期），靠弹性缓冲增删**SKP**解决（SKP不携带信息，是可牺牲符号）；Lane走线不等长靠**去偏斜**；比特边界靠COM、EIEOS这类'不可能自然出现'的图样对齐。排障看现象即可猜：加扰坏→全链路均匀随机误码，编码坏→错误很集中，条带化坏→有规律的字节错位。
  - 6. 均衡把被压扁的方波撑回来：发送端**3-Tap FIR**（C-1前标压码间干扰、C0主标、C+1后标补高频），三个系数组合成**Preset**，规范只给**P0~P10**共11组（P4偏短距、P7/P8偏长距）；接收端**CTLE**放大高频分量、**DFE**用已判比特修正下一个判决。DFE判错会引发**成串突发错误**，Gen5用**Precoding**把数据从绝对电平改成是否跳变，长串错被压成首尾两个孤立错，代价是误码率翻倍但**LCRC**能查、重传便宜。均衡在**Recovery.Equalization**分Phase 0~2谈判，误码率门槛**10⁻⁴**。
- ✅ **值得学**：排障按错误分布定位：均匀错查**加扰**、集中错查**编码**、规律错查**去偏斜**。
- 📖 **深入解读**：把PCIe链路想成打电话：上层交下来的**4 KB**请求到了物理层还只是一堆字节，物理层的活儿是把它变成一对**差分线**上的电压摆动，再让对方一个不差地还原。它干三件事：**翻译**（并行变串行、字节变电压）、**保序**（字节摊到多条**Lane**再拼回）、**谈判**（用**TS1/TS2**有序集商量跑多快、几条Lane、信号够不够好）。芯片里它其实是两块：**PCS**是纯数字逻辑可仿真，**PMA**是模拟硬核只能配置，中间靠**PIPE**接口连，所以仿真里看得到状态机在跳却抓不到TS1波形。另外记住**GT/s**是符号率不是比特率，Gen3的**8 GT/s**扣掉编码只剩约**985 MB/s**；链路必须先从最皮实的**2.5 GT/s**建起来再逐级爬速，爬不动就停在那一级。
- 🖼 **文中图片**（原文）：
  - https://mmbiz.qpic.cn/sz_mmbiz_png/4O9ciaNKw9nZOntcrIycWdibE7LHSMuMDlXzRUjHIIIFXcwD2Ysv9OxzCbiasnt01hseClvuuUwQV8FoddibQDjHxXCwaibsrsfQ2XGqc5266R4U/640?wx_fmt=png
  - https://mmbiz.qpic.cn/mmbiz_png/4O9ciaNKw9nbOgANQnomHrzvpbkicyyCbfxb2evC7pZV71EKPiaBwGicibpdgwLehhZUibC8icBIKUYvgolmlJIeUSllicjE5NkjzlFSmrSFWGD3b6c/640?wx_fmt=png
  - https://mmbiz.qpic.cn/mmbiz_png/4O9ciaNKw9nZPIbc5oQL0ticmBDRhw7Bvu4zM7cic90qIaY1R6fmLMbH1rj9NG2ESaLLiaN7ZtusajGjMncLw2DiaIFykuZKJTMAUw5ndic51KgjQ/640?wx_fmt=png
  - https://mmbiz.qpic.cn/mmbiz_png/4O9ciaNKw9naPmVtayqTRc8uKL06SoCiaHoecnE4VqibjRcUyiatHcz5iavwluf8w3f5704NXfhb8z0SxUqwWs7FpqGUicuqbc0K3sjmYG6gtvWzo/640?wx_fmt=png

### PCIe从0到1系列（五）：链路训练—LTSSM 十一个状态
- 📅 2026-12-15
- 🔗 https://mp.weixin.qq.com/s/ra6JT5BrN-zXgR4ay9zomw
- 💡 **核心**：**LTSSM** 靠 **TS1/TS2** 把 PCIe 链路练通并逐级提速
- ▍**要点**：
  - 1. 链路训练要谈成七件事：**比特锁定**、**符号/块锁定**、**链路宽度**、**Lane极性**、**Lane翻转**、**去偏斜**、**速率协商**，且有严格顺序依赖（块锁定在比特锁定之后、去偏斜在宽度之后、提速在前三之后），这七件事全靠同一种报文 **TS1/TS2**（固定 **16个符号**、无地址无序号、**无重传机制**）反复互发确认，所以训练又慢又笨但可靠。
  - 2. **11个状态**分四条支路：主线 **Detect→Polling→Configuration→L0** 负责从没有到有，**Recovery** 负责从有到更好（切速率、纠错、重训都走它），**L0s/L1/L2** 省电支路和 **Hot Reset/Disable/Loopback** 三个编外状态负责从有到暂时没有；4+1+3+3=11。
  - 3. **Detect** 与协议无关，纯电路判断：发共模电压脉冲，靠对端接收端的 **50Ω下拉电阻** 让充电曲线变快来确认对面有人，因此任何速率下都可靠，训练必须从它开始。若状态机一直在 **Detect.Quiet/Detect.Active** 之间空转，先查参考时钟、**PERST#** 是否释放、对端供电时序，抓波形和看协议都没用。
  - 4. **Polling** 第一轮永远跑 **2.5 GT/s**（唯一几乎任何信道都能过的速率）：发满 **1024个TS1** 且收到 **8个连续TS1** 才完成锁PLL与符号边界，超时 **24ms** 退回 Detect；Polling.Configuration 改发 TS2，要收到 **8个连续TS2** 且自己发满 **16个**，超时 **48ms**，是典型的双向确认。侧门 **Polling.Compliance** 和 **Loopback** 测完不回 L0，直接回 Detect。
  - 5. **Configuration** 由下游端口 **DSP当Leader**、上游端口 **USP当Follower** 做四次问答定宽度与编号；宽度是逐条 Lane **试出来的**而非读寄存器读的，所以 x16 卡实跑 x4 是**合法降级**、日志里查不到，只能去数哪几条 Lane 没响应。两套隐形自动纠错：**极性反转**在 Polling 阶段靠 COM 码取反发现并翻转解码逻辑，**Lane反转**在 Configuration 阶段建重映射表解决，但只支持整体反转，中间乱序救不了。
  - 6. **Recovery** 是流水线 RcvrLock→(Speed)→(EQ)→RcvrCfg→Idle→L0：切速率必须双方同意，Gen3+ 首次升速要跑 **EQ四个Phase** 最耗时；EQ 谈不拢不报错而是**降一档重试**，所以现场常见标称 Gen5 实跑 Gen3 而日志干净。省电三兄弟代价递增：**L0s** 硬件自动、纳秒级、链路层完全无感；**L1** 需 **PM_Enter_L1 DLLP** 握手且醒来要重走训练；**L2** 关断 **Vcc** 只剩 **Vaux**。调 L0s 先看 **N_FTS** 是否异常变大，它涨说明信号质量在变差。
- ✅ **值得学**：排链路问题先分层：卡 **Detect** 查供电时序，宽度降级去数 **Lane**，提速慢查 **EQ**，别急着翻日志。
- 📖 **深入解读**：插卡开机几毫秒就能传数据，是因为链路自己把条件谈好了。两台陌生设备要谈成七件事：从数据边沿里恢复时钟、找到符号边界、数清几条 **Lane** 通、纠正 **D+/D-** 与 Lane 顺序、多 Lane 去偏斜、再试出真能跑多快。这些全靠 **TS1/TS2** 这种无地址、无重传的笨报文反复确认，慢但可靠。**状态机**就照依赖顺序排：**Detect** 用 **50Ω** 负载的充电曲线判断对面有没有人，**Polling** 固定在 **2.5 GT/s** 锁节拍，**Configuration** 由下游端口当 **Leader** 定宽度与编号，进 **L0** 后读能力寄存器发起 **Retrain**，再经 **Recovery** 提速与均衡。抓住这条主线，就能分清故障是电没通、线没通，还是信号质量差。
- 🖼 **文中图片**（原文）：
  - https://mmbiz.qpic.cn/mmbiz_png/4O9ciaNKw9nbIAfhSX4B1YdoTBH9fPJ0FibPesqOmkUWjRmlTNkibWPvOw2mT3fjia66tBYibL1TBhSRSXd5wEZGjvK3pYuKSjibbibrmZNXFIb4D8/640?wx_fmt=png
  - https://mmbiz.qpic.cn/sz_mmbiz_png/4O9ciaNKw9nZlsjvYicd3fGCqMiagibdJgJIgPkEyKQRL6lXiaRZ359mtDNreG8k2FyrX6B3Rm4CGicewR7wSaVVNJ80e8ksbwiaYUgOSnRIbBNZL8/640?wx_fmt=png
  - https://mmbiz.qpic.cn/mmbiz_png/4O9ciaNKw9naDfKElWnSucVDibt8jP79erJIIZhdXpGib8JWiatpg54SZ1088CR6aAHpGicvSZvhaMVu93ciaoDlyKbic2r7mzr5XonH2O5mNFAq2c/640?wx_fmt=png
  - https://mmbiz.qpic.cn/mmbiz_png/4O9ciaNKw9naUt04C5wMrg5gU5MJBN2m4xyibgm7wBdXXsd0Wb1wiaz3rvxvyz2mNacRibL7wR9Ht601OwoLzOG5IjibKBjEiak3ZsZwkK28nQaibw/640?wx_fmt=png

### PCIe从0到1系列（六）：配置空间—设备的身份与地盘
- 📅 2026-12-15
- 🔗 https://mp.weixin.qq.com/s/_SLZyd9BN2s-R2qYBSQHRg
- 💡 **核心**：**配置空间**让PCIe设备自报身份、领取地址地盘
- ▍**要点**：
  - 1. CPU眼里只有地址没有设备，系统存在三套编号：**配置空间**（每功能固定**4KB**，走ECAM或CF8/CFC）、**内存空间**（BAR申请，普通load/store即MMIO）、**端口IO**（**64KB**，IN/OUT指令，如今只剩VGA和串口卡在用）。三者中只有配置空间位置固定、无需任何前置条件，是整个启动流程唯一的支点。
  - 2. 从'卡插着但不认识'到'驱动可用'有**五步死顺序**：读身份→探大小→写地址→放开**MSE**→放开**BME**。想读信息得先有地址、地址又写在设备里，破解办法是'配置空间位置是死规定'。顺序错乱后果难看：BAR没分配就开MSE，设备拿全0解码极易撞上**DRAM低地址段**；只开BME不开MSE则请求发得出去收不到回应，看着像丢包其实是本地权限没给。
  - 3. 4KB是三段拼出来的：前**64字节**标准头偏移焊死（Vendor ID在0x00、Command在0x04，1995年的声卡和2026年的GPU一致）；**0x40-0xFF**是能力**链表**，0x34存首指针，只能从头遍历不能直跳MSI-X；**0x100往后3840字节**住AER、SR-IOV、Resizable BAR，且必须走ECAM——因为CF8/CFC只用bit7:2表示寄存器号，8位最多寻址**256字节**，物理上够不着。
  - 4. **ECAM**把配置空间铺进内存当数组读：预留**256MB** = 256总线×32设备×8功能×4KB；地址拼法是基址+总线**<<20**（每总线1MB）+设备**<<15**（每设备32KB）+功能**<<12**（每功能4KB），层层嵌套一位不浪费。基址不固定在0xE0000000，由固件通过**ACPI的MCFG表**下发。移位写错是最阴的bug：不报错、只是数据不对，拿lspci对一遍比盯代码快。
  - 5. 落到链路上，配置访问用专用TLP **CfgRd0/CfgWr0**（Type 0b00100/0b00101），**按ID路由**而非按地址——因为访问那一刻设备还没有地址；配置写不是posted，必须等**Completion**往返。读不存在的设备不会卡死，是**RC伪造UR Completion**返回全F。所以：读配置空间全F=这里没设备，读内存空间全F=设备在但MSE没开不理你，两者修法完全相反。
  - 6. **Command寄存器**（0x04）上电复位全0，设备出厂即'装死'：bit1 **MSE**不开则读写BAR全F（能解释验证里一大半'设备不识别'），bit2 **BME**不开则寄存器正常但DMA永远等不到数据，两位互相独立。**BAR**用'哪些位不能写'表达大小：写全1读回，**size = ~mask + 1**，属性位不计入掩码，结果必是**2的幂**（测出3MB/6MB说明RTL掩码漏位）。64位BAR要分两次32位写，中间几十拍地址半新半旧，所以规范强制**改BAR前先清MSE**。
- ✅ **值得学**：排查'设备不识别'先查**MSE/BME**与**BAR掩码**，再怀疑链路和地址映射。
- 📖 **深入解读**：开机头几百毫秒，CPU其实谁都不认识：它不知道槽上是显卡还是网卡，甚至不知道有没有插卡。CPU眼里只有地址，没有'设备'这个概念，所以想访问硬件，就得先把设备资源'投影'进地址空间。PCIe把这件事压缩进一块**4KB**的地方，叫**配置空间**——它像设备的档案室，记着你是谁、要多大地盘；分到的地盘则记在内存空间里，由BAR申报。设备出厂时Command寄存器全是0，等于'装死'，软件必须按**五步顺序**把它唤醒：读身份、探大小、写地址、开MSE、开BME。BAR的设计最妙：设备只要'焊住'低位的一些0，系统写全1再读回来取反加一，就算出了它要多大。这套机制加上**ECAM**的地址算法，撑起了从lspci到驱动加载的全部设备管理。
- 🖼 **文中图片**（原文）：
  - https://mmbiz.qpic.cn/mmbiz_png/4O9ciaNKw9nbfB73TwL73aQeSpcsg36QA8oVUW2Ho9cIMNTKibd2JjxiavtTqib3cUvUjjqVxfCfeu8vBvEmeMlsg1iaxiaR3k2HAZ7KKfxpMsRsQ/640?wx_fmt=png
  - https://mmbiz.qpic.cn/mmbiz_png/4O9ciaNKw9naSicLhv91ybKSfoM8U7CGLgYGX979voIHJhmzCVYTMlv7r9bKmiaBHE9X7QYK54icHibqOOctEZEcZIPrrWdXNAP1ksIBIicnKnPFA/640?wx_fmt=png
  - https://mmbiz.qpic.cn/mmbiz_png/4O9ciaNKw9nZHBd29w50MvPVcWl8iaxxhiac3V3woO43RQOia9nqIiaibYGALPGXVcCTic7LUdnh0EAZM8bYjSdSvk3rALLzC8iaAf3fHBLxjU6xRBE/640?wx_fmt=png
  - https://mmbiz.qpic.cn/sz_mmbiz_png/4O9ciaNKw9naMibibGU4Y6TJrGicUKMvooWym2Gcp005q7VH3zLZ3ajnh37beT4ajWCbtn5QrnvNZial2aRGezgXqt748PILE8pe4BZIEbOLo4f4/640?wx_fmt=png

### PCIe从0到1系列（七）：枚举——把一棵树从 BDF 到 BAR 点亮
- 📅 2026-12-15
- 🔗 https://mp.weixin.qq.com/s/aJ-C9C3zQ4vIVS3DO3IpSw
- 💡 **核心**：PCIe枚举=用**DFS**建**拓扑表**、**编号表**、**地址表**
- ▍**要点**：
  - 1. 枚举的位置与目标：物理层/LTSSM把线打通后、驱动加载前，系统处于'三无'状态——不知挂谁、叫什么、地址在哪；枚举同时建**拓扑表**、**编号表**（BDF与各级桥总线号）、**地址表**（BAR与桥窗口），缺任一角的现象都是'设备在但用不了'，这也是最难查的地方。
  - 2. BDF是16bit身份证：Bus **8bit（256条）**由枚举分配、Device **5bit（32个）**靠逐个敲门探测、Function **3bit（8个）**，共**256×32×8=65536**份配置空间；配置空间的最小单位是**Function**不是盒子。偏移**0x0E**的**Header Type**低7位决定遍历边界：**0x00=Type 0叶子**（回头）、**0x01=Type 1桥**（深入），**bit7=1**则继续扫Fn1~Fn7。
  - 3. Bus号是DFS'排'出来的不是'算'出来的：软件只有一个全局递增计数器，遇Type 1桥发号、遇叶子回收、遇空槽位跳过；文中第⑥步新总线号是**4**而非2+1=3，因为3已发给DSP0。**空槽位读回0xFFFF不消耗编号**，扫到就加一是自研RC的典型bug；**Subordinate先填0xFF放开**，子树扫完再回填（DSP0.SUB=3、DSP1.SUB=4，逐级收敛到4）。
  - 4. 枚举是**三遍独立遍历**且依赖单向：第一遍CfgRd0扫Dev 0~31认人编号，空槽位只读**0xFFFF**不报错（PCI兼容性设计）；第二遍用**Write 1s**探BAR尺寸——写0xFFFFFFFF读回**0xFFF00000**取反加一得**1MB**，探测前须关**MSE**、探后必须回写真实基址；第三遍对齐**MPS/MRRS取路径最小值**（木桶效应）、配**MSI/MSI-X**（写内存而非拉电平）、最后置**MSE(bit1)/BME(bit2)**总闸。
  - 5. BAR低4位是说明书不是地址：bit0区分Memory/I-O，bit2:1区分**32bit/64bit**，bit3为**Prefetchable**（判据是读地址有无副作用，控制寄存器绝不能预取）；一个**64bit BAR连占两个槽位**，BAR0占64bit就吃掉BAR1，按单BAR独立扫描地址必然重叠。
  - 6. 桥窗口与TLP类型转换：Type 1桥的**Memory Base/Limit**（0x20/0x22，可预取那对0x24/0x26）必须完全覆盖下游所有BAR，漏一个则配置空间照样读得到（走**ID路由**）但寄存器读错、BAR分配失败；配置包一路是**Type 1**，直到最后一跳由父桥改写成**Type 0**才被消费，所以BDF错一位包会被半路吞掉，软件只看到超时或UR。
  - 7. 验证六大盯点：UR后是否继续扫下一个Dev、多功能是否扫到Fn1~7、**SUB是否回填**、64bit BAR是否按两槽处理、MSE先关后开的顺序、枚举档案**ep_enumeration_status**是否正确落进**config_db**；枚举bug常不表现为枚举失败，而是延迟成**DMA读回错数据、MSI丢中断、PM进不去L1**。
- ✅ **值得学**：Debug PCIe永远先查枚举：把**BDF表**与**BAR地址表**打印出来对齐预期拓扑，八成问题自己显形。
- 📖 **深入解读**：按下开机键那一刻，CPU对刚插上的卡一无所知：不知道是显卡还是网卡，不知道过了几级Switch，甚至不知道有没有插东西。**枚举**就是路修好之后、发货之前的清点登记。系统从**Bus 0**开始用**DFS**对Dev 0~31逐个发配置读，Vendor ID不是**0xFFFF**就算有设备；**Header Type**读到**Type 1**桥就往里钻，读到**Type 0**叶子就回头，bit7为1还要多扫几个**Function**。每遇一个桥发一个新**Bus号**，**Subordinate**先填**0xFF**占位、子树扫完再回填，所以编号是走出来的不是算出来的。第二遍用**Write 1s**问出每个**BAR**多大并给桥开窗口罩住下游，第三遍对齐**MPS**、配**MSI**、开**MSE/BME**总闸。三张表建齐，这块卡才算真正存在。
- 🖼 **文中图片**（原文）：
  - https://mmbiz.qpic.cn/mmbiz_png/4O9ciaNKw9nYb8ef40ZQQHgrrjbgvju5OqztyVjL4Yojy4BpKic7DLVCGAQrKpwl5HNfibiafpAeMicCtrGW5Ql5stgQl0HfDql5ibKnClZ6x7GlE/640?wx_fmt=png
  - https://mmbiz.qpic.cn/mmbiz_png/4O9ciaNKw9nazFhvlA9LKgHkJcXudfnJuQvaWMyjQxnFqttTvBmaYBZqtwZoyJqNs8gdQUg9lPfga2TxsG2ZQMTvFP3X75IxdJd4h4OHQaEs/640?wx_fmt=png
  - https://mmbiz.qpic.cn/sz_mmbiz_png/4O9ciaNKw9nbOovzuiaIvQgZFRfsyUnria1YmNChyTribhianVZydZIj0Ckr8icpoJsuZJ6FLfZrc81MXJbV3p1jlSia5icEibXutibfKia5hZibA5ggL3I/640?wx_fmt=png
  - https://mmbiz.qpic.cn/mmbiz_png/4O9ciaNKw9naxRsic8DkzoHgOFY0HSibic6OJiafp0ticTcxdibbHfkibQXv7lHickzFxzFmJibkyev5ic5MQR65Pw6IUH6mvsSA7cfx63KicwUkfCEbKTA/640?wx_fmt=png

### PCIe从0到1系列（八）：AER——错误明明发生了，为什么日志里什么都没有
- 📅 2026-12-15
- 🔗 https://mp.weixin.qq.com/s/I4KKreNPr7-LCmZARz0Zeg
- 💡 **核心**：**AER**只报告不修复，日志空白多因**五道门**未开
- ▍**要点**：
  - 1. **AER**（Advanced Error Reporting，扩展能力 ID **0001h**）名字里的 Reporting 就是它的边界：只负责报、不负责修。分工上 **FEC** 修比特、**CRC/LCRC** 判完整性、**Replay** 重发救回、AER 记录并通知、**DPC** 隔离链路、驱动决定复位——所以关掉 AER 不会让错误消失，只会让错误隐身；FEC 修好一次也可能是链路裕量下降的第一个信号。
  - 2. 错误分 **Correctable** 与 **Uncorrectable**（后者再分 **Non-Fatal / Fatal**），但名字不决定等级：一个不可纠正错误到底算 Fatal 还是 Non-Fatal，由 **Uncorrectable Error Severity** 寄存器逐位决定（位=1 为 Fatal，位=0 为 Non-Fatal），例如 Data Link Protocol Error 默认 Fatal、Completion Timeout 默认 Non-Fatal、Replay Timer Timeout 归入可纠正。另有 **Advisory Non-Fatal**：检测者不是最合适的处理者时改用 **ERR_COR** 提示，所以看到 ERR_COR 别急着宣布数据已被修好。
  - 3. 三条上报通道各司其职：**Completion Status**（Non-Posted 请求的 3 个 bit，其中 **CRS** 在枚举阶段天天出现，解释读回全 1 与重试）、**Error Message**（ERR_COR / ERR_NONFATAL / ERR_FATAL，受 **Role-Based Error Reporting** 影响可降级成 ERR_COR 甚至不发，也可被软件升格为 Fatal）、**Poisoning**（TLP 的 **EP 位**置 1，包被完整送达但数据不可信，重放救不了它）。
  - 4. 从出错到日志要过**五道门**：检测→**Mask**→**Severity**→使能→Root 汇总。Mask=1 只是不发消息，状态位照样置 1，但不会写进 Header Log、TLP Prefix Log 和 First Error Pointer；使能是 **Command 的 SERR# Enable（bit 8）总闸**加 Device Control 四个类别位，SERR#=0 时开关开得再漂亮也没用，且它不影响 ERR_COR 转发。现场最常见的哑火就是「本地状态位亮着、系统一条日志都没有」，先查这四件事，比换卡快得多。
  - 5. 读寄存器要按固定四步：Status（+04h/+10h）→ Mask（+08h/+14h）→ Severity（+0Ch）→ **First Error Pointer** 与 Header Log（+18h/+1Ch），且偏移都是相对本 Function 的 **AER 基址**。四条铁律：状态位是**粘滞记录不是计数器**（清前一次和一百次都读到同一个 1）；**W1C** 写 1 清除，必须先存快照再清，别为界面干净而批量清；First Error Pointer 只说本设备第一个不可纠正错误，不能跨端口比先后；Completion Timeout 未必有 Header Log，日志为空不足以否定超时。验证时要专门注入两个不同类型、不同优先级的连续错误，检查 First Error Pointer 的更新条件。
  - 6. Gen6 用 **PAM4** 跑在 **FLIT Mode**：一个 FLIT **256 字节** = 236 字节 TLP + 6 字节 DLP + 8 字节 CRC + 6 字节 FEC，FLIT 与 TLP 不能一一对应。关键误判是 **FEC Uncorrectable ≠ AER Uncorrectable ≠ Fatal**，后面还可能靠 NAK+重放救回，因此不能把每次 FEC 纠错机械翻译成 Receiver Error 日志。量化要看 **FBER Measurement**：100 万个 FLIT 中 5 个 Invalid 即 **5 ppm**，这不是 BER、不是丢包率；**Flit Error Counter** 边增边减，两次相减不等于期间错误总数；FLIT Logging 是独立能力（ID **0032h**）。
- ✅ **值得学**：排错先按检测→Mask→Severity→**SERR# Enable**→Root 五道门逐道排查，再谈换卡。
- 📖 **深入解读**：把 PCIe 链路想成快递：**FEC** 和 **CRC** 负责打包与验货，**Replay** 负责重发，**AER** 只是那张「投诉单」，**DPC** 负责封路，驱动才是修理工。日志空白不等于没出错——错误要穿过检测、**Mask**、**Severity**、使能、Root 汇总这五道门，才会落到 journalctl 里，任何一道关着就哑火，而现场九成是 **SERR# Enable** 为 0 或类别未使能。Gen6 又添一层：FLIT 里 **FEC 纠不回来** 不代表 AER 判死，重放还能救回来。看懂这套分工，才不会凭一个状态位就下结论。
- 🖼 **文中图片**（原文）：
  - https://mmbiz.qpic.cn/sz_mmbiz_png/4O9ciaNKw9nZzJ7B5j2nicCU1E5QT0ic6lwA09vwkKMtZmL7K3CzcKaB3tEamcJKvdBeqXNF34rOzYWeOuN9IYZlgicuy2qBISxaBoFpJVH36AQ/640?wx_fmt=png
  - https://mmbiz.qpic.cn/mmbiz_png/4O9ciaNKw9nafpQCIiacyBd4gttCib3ic1u192nfibtxX5cIaXOXibQHsydgVRSfMywicboKRicMdR8L41koTg6lrWeqFoK2rkALic8Inl3cH5gNfXIs/640?wx_fmt=png
  - https://mmbiz.qpic.cn/mmbiz_png/4O9ciaNKw9nboaFn2ic3ZSs2CUDlr7ykaUR2vg0icvI5dYVc44wuZZH95icVnEEicEhBkvuicHicsj4pvvhmAZg2Ku374keE7SZAJFeSJR260fRkIs/640?wx_fmt=png
  - https://mmbiz.qpic.cn/sz_mmbiz_png/4O9ciaNKw9na3LDOcvoQmCxKJNVXU55clUmdJSUs0AJuvflbAiboePTcH84ucpehXnYgkpTBeianTcEjXK224zEFGe3542ANurC5M8saicDugBM/640?wx_fmt=png

### PCIe从0到1系列（九）：中断——从一根线到一个地址写，到底是怎么送到 CPU 的
- 📅 2026-12-15
- 🔗 https://mp.weixin.qq.com/s/JODA9Yfa6QRlzFPiuB_-Cg
- 💡 **核心**：中断从**一根线**到**一次地址写**，六段责任链只换中间两段
- ▍**要点**：
  - 1. **六段责任链**是排障骨架：②设备产生请求、③请求怎么送出，是INTx/MSI/MSI-X唯一有差别处；④中断控制器接住、⑤CPU进中断、⑥驱动处理三种机制完全共用。现场可二分：换设备同槽位能来→问题在②③；换卡也不来→查④⑤（芯片组配置、中断控制器路由）。
  - 2. 中断只有两种送法：**边带**（另拉一根专用线，INTx）与**带内**（复用数据通路发一个写内存的包，MSI/MSI-X）。INTx共**4根线**INTA#/INTB#/INTTC#/INTD#低电平有效，PCIe链路里没有物理线，用**Assert_INTx(0x20~0x23)** 与**Deassert_INTx(0x24~0x27)** 消息模拟虚拟线；清了中断源却忘发Deassert，桥的虚拟线永远Assert，表现为**中断风暴、CPU 100%**。
  - 3. INTx慢在**中断应答周期(INTA)**：CPU只知道'有中断'不知是谁，必须停下来问'你是几号'，控制器再把**8bit向量号**放回总线，一来一回是几十到上百个周期；再加上**共享、无向量、电平型**三个固有缺陷。注意**Command.Interrupt Disable(bit 10)** 只关INTx，对MSI/MSI-X完全无效，很多人在这位上白折腾。
  - 4. MSI把中断变成一次**Posted Memory Write**：地址高12位固定**0xFEE**（x86保留窗口），中间8位是目标核的**APIC ID**，Message Data只有低8位是**向量号**。Capability长度有10h/14h/18h/1Ch四种（按固定长度解析会吃掉下一个Capability）；**MMC是能力、MME是配额**，MME写超MMC规范说'行为未定义'，中断会发到不存在的号上。
  - 5. MSI包有五条强制约束：**Length=01h、First BE=1111b、Last BE=0000b、No Snoop=0、Relaxed Ordering=0**，目的是保证'先写数据、再发中断'不被重排。性能优化时打开RO位，仿真一切正常、上系统偶发读到旧数据。MSI只有一份Data，向量号必须**连续**，凑不出连续8个号就得调小MME——这正是MSI-X搬家的理由。
  - 6. MSI-X把表搬进**BAR**：Table BIR/Offset指向表项（每项**16字节**，控制DW只有**bit0是Mask**），PBA BIR/Offset指向挂起位数组；Table Size(bit 10:0)最多**2048**个向量。两个顺序不能反：驱动**先清Mask再读PBA**（反了漏事件），ISR里**先清设备状态位再清PBA**（反了丢事件）。三机制硬件互斥：MSI Enable=1自动禁INTx，MSI-X Enable=1禁MSI与INTx。
- ✅ **值得学**：把中断当**计数器**验：每次事件核对消息数，屏蔽时核对**PBA**，解除后核对补发。
- 📖 **深入解读**：想象设备要喊CPU一声：老办法**INTx**是在数据通路外另拉一根线，线拉低就算喊了，但4根线要共享，CPU还得发**应答周期**问'你是谁'，几十上百周期白扔。MSI换了思路：通知也当一个写包发过去，往**0xFEE**段写32位数据，地址定哪个核、数据定哪个向量，一次写完直接进ISR。MSI-X再把表搬进**BAR**，最多**2048**个向量各有独立地址。关键是八步旅程是**串联**的：设备发没发、链路送没送到、RC认不认、驱动清没清状态位，任一环断了现象都是'没中断'，所以必须逐段二分定位。
- 🖼 **文中图片**（原文）：
  - https://mmbiz.qpic.cn/mmbiz_png/4O9ciaNKw9nZKLzGw76NGhDkBNibBbibibWOebE24hXLGKPkJibf8dmnxKiaBnhBiaWgQbJaDaJl7qdSEb4K2AwTbNvunicH3zq4oS4SB0xnZrOzS78/640?from=appmsg
  - https://mmbiz.qpic.cn/mmbiz_png/4O9ciaNKw9naKbLrVIEvpF39MFibVYm1jx7sMLTsgwemjcJkibSNH5uupkR1F4W4jaLKG5wxAUlkR3RLHbC8uM9lcMDRSHbHiaFKlxy7OephdM0/640?from=appmsg
  - https://mmbiz.qpic.cn/sz_mmbiz_png/4O9ciaNKw9nYcK6wib0zLUIglKrEibHEMDqmqibXO8Rol7qkc04pLxP8pmOWbysCzseTldw7jQbYUXa6vKXe9aFwBbRicuh3siaEQ4KmjvmjBJbTA/640?from=appmsg
  - https://mmbiz.qpic.cn/sz_mmbiz_png/4O9ciaNKw9nYXKXLI0eQiaLXT28XQicuhvtqS3S9V1YW7ibdiavjpczzkwlpw6vicuHtdtpXA8tznXYDibrickWYPTEvLxq8zqE4KMPUJjwLDGy2yWI/640?from=appmsg

### PCIe从0到1系列（十）：流控机制—接收端凭什么说“我接得下”，信用到底怎么算
- 📅 2026-12-15
- 🔗 https://mp.weixin.qq.com/s/APXeXgTurSDSN5z5PkKcUw
- 💡 **核心**：PCIe流控是**逐链路逐VC**的**六本信用账**，只让等、不丢包
- ▍**要点**：
  - 1. 流控不是端到端管道，而是**逐Link、逐方向、逐VC**分别记账；每个VC里分**PH/PD、NPH/NPD、CplH/CplD**六本独立账，中间Switch先吃进自己的缓冲再按下一段额度转发。分开记账再配上**Posted可越过被挡住的NP**，才能避免大块MWr吃光额度→读请求发不出→完成包回不来的**闭环死锁**。
  - 2. 信用单位两条：头**一个TLP算1个**（3DW/4DW、带不带ECRC都一样），数据**1个=4DW=16字节**且一律**向上取整**。所以68字节的MWr要扣**1 PH + 5 PD**（不是4个），**Byte Enable不影响**扣减量；MRd 512B只扣**1 NPH**，Config/IO Write要扣**NPH+NPD**。
  - 3. 账本里没有"剩余"字段，只有三个累计量：发送端**CC**（已发出，只涨）和**CL**（对端允许上限，被DLLP**直接覆盖**），接收端**CA**（缓冲真正腾出后才涨）；可用量=**CL−CC**。门控用模运算 **(CL−CC−Required) mod 2^W ≤ 2^(W−1)**，只比半个计数器，因此头字段8位最多**127**、数据字段12位最多**2047**（约32KB）。
  - 4. UpdateFC报的是**累计值而非增量**，因为DLLP不走TLP的Ack/Nak重传，丢一条"+4"就会永久少4个额度且**不报错**；报累计则后来的24直接覆盖丢失的20。频率硬要求：每个非无限额度至少每**30µs**通告一次（**Extended Sync**置1放宽到**120µs**）。DLLP固定8符号、**不消耗TLP信用**。
  - 5. 性能上限会反咬人：Gen5 x16单向约**63GB/s**，若对账往返**1µs**就需约**3900个数据credit**，已超2047上限，所以高速链路必须用**Scaled Flow Control**（通告值乘1/4/16解读，基本单位仍是16B）。另有下限：P与Cpl的数据额度至少能装下一个**Max_Payload_Size**，否则表现为"**小包能过、大包不动**"。
  - 6. 归还时机是"缓冲**腾出来**"而不是"收到了"：包到→校验入内部队列→后级接走→CA才涨。提前归还会造成压测跑几分钟后才丢数据、波形上每包LCRC都对。区分三个时间点：**ACK**只证明本段收对、**UpdateFC**只证明腾出、**Completion**只证明NP事务有结果，而**Posted写没有完成包**。验证要造八个场景，尤其别把InitFC里的**0当成零空间**（那是**无限**）。
- ✅ **值得学**：排障先分症状：流控只会让人**等**，任何**丢包**都要去查缓冲深度、**归还时机**和后级背压。
- 📖 **深入解读**：把PCIe链路想成一段段收费公路：车（TLP）上路前，必须先问下一段"你还有没有车位"，这就是**流控**。关键在于它不是端到端一问到底，而是**每一段链路各有一本账**，Switch在中间换账本，所以"我这侧有额度"和"终点接得下"是两回事。接收端从不告诉你"还剩多少"，它只报**累计允许值**（CA→UpdateFC→CL），发送端自己算**CL−CC**；头按个数算、数据按**16字节**向上取整，六个池子分开管，谁空了谁说话。为什么重要：仿真里吞吐突然掉一半、每个包都对却不再发包，八成是**额度用完**或**提前归还导致的信用泄漏**；而流控**从不丢包、只让人等**，所以任何"丢"的根因都在门控之后的缓冲、归还时机或后级背压上。
- 🖼 **文中图片**（原文）：
  - https://mmbiz.qpic.cn/mmbiz_png/4O9ciaNKw9naokjSACmhD8wzLzxfahlcC2yIzVfbe4ko4kXc6icrs9BOSAqUzicmtibiauOVQexoicg3iabFiatfqwvrAibNdMLvicYISpliaDD9RNJa1w/640?from=appmsg
  - https://mmbiz.qpic.cn/mmbiz_png/4O9ciaNKw9nZ0EnZ7BibHPOBNVWsicGc0FMSicJhuccY1MZ9fIEOBmQ7CPYeibSlo2qLYHx5IOLw9L5CULS27icsKicRTqX6Etc1YVggcibfo8GYF6I/640?from=appmsg
  - https://mmbiz.qpic.cn/sz_mmbiz_png/4O9ciaNKw9nbiaemU1ibevgFLPuiaMZ98BT4BKp6icXoF7iawhPbuIibguKr3Wqurw2iaCMZwrMh2KxV7Z7jvPKpvCB1BjYPjPXjKxze6P8MuBWE7oc/640?from=appmsg
  - https://mmbiz.qpic.cn/sz_mmbiz_png/4O9ciaNKw9na4t4UUc2FEFuLKHsGOquuZGRKje1Z03SdFiaJSPofjDUfjto7zEibnjAAyKuLzSz2adw6C2GrcvqjGHujLGUibVcibpj4ALd4gMhw/640?from=appmsg

### PCIe从0到1系列（十一）：服务质量（QoS）—数据包谁先走
- 📅 2026-12-15
- 🔗 https://mp.weixin.qq.com/s/o07Xh5-A8BBzvxe4LodxcQ
- 💡 **核心**：**TC标签**+**VC车道**+两级仲裁：PCIe决定谁先走
- ▍**要点**：
  - 1. 流控管**能不能发**，QoS管**谁先发**：链路一拥塞，流控开始限速、QoS同时开始排序，靠给每个TLP打优先级标签实现差异化服务，视频会议的包能插队、拷电影的包乖乖排队。
  - 2. 四个零件分工明确：**TC**（TLP头部3bit，0~7共8档，数字越大越急）、**VC**（最多8条独立硬件Buffer车道，VC0~VC7）、**VC仲裁**（一个端口内先取哪条道）、**端口仲裁**（Switch/RC出口先放哪个入口进来）；记法就是先贴标签、再分车道、然后定先后。
  - 3. **TC/VC映射**由VC Resource Control Register的8bit字段配置，三条铁律：同一链路两端映射必须一致、**TC0永远映射VC0**、一个TC只能进一个VC（一个VC可收多个TC）；两端配错不会报错，只会静默把高优先级包丢进低优先级车道。
  - 4. 实际能用的VC数量由**最短的那块板**决定：x86的MCH一般只支持2个VC，多数PowerPC和PLX Switch只支持1~2个；软件读VC Capability里的**Extended VC Count**，值n表示除VC0外还有n个，所以宣称支持8个VC的设备大概率只用VC0。
  - 5. VC仲裁三种方式：**严格优先级**（编号大的先走，默认零配置，隐患是低优先级被**饿死**，必须限制高优先级注入速率或在Switch出口调节）、**分组仲裁**（按Low Priority Extended VC Count分高低组，高组严格优先、低组选硬件固定或WRR）、**硬件固定**（纯轮询、绝对公平但无法差异化）。WRR靠**VC Arbitration Table**加权扫描，且要整张表改完再置Load位一次性生效，避免半新半旧。
  - 6. 端口仲裁是另一套三种：**硬件固定/WRR/TBWRR**，每个VC独立一张表，只有Switch和RC支持、EP不允许，RC通主存那条路的表藏在厂商自定义的**RCRB**里；TBWRR引入固定**100ns时隙**，最多128个阶段，扫完一圈正好**12.8μs**服务间隔，是等时同步业务的必需。
- ✅ **值得学**：低优先级不转发先查高优先级注入速率；配映射先核对链路两端是否一致。
- 📖 **深入解读**：把PCIe链路想成公路：一边开视频会议，一边拷几百G电影，两拨车挤在一起。流控管“还有没有车位”，QoS管“凭什么让谁先走”。三步：给每个TLP贴3bit的**TC**标签（0~7，越大越急）；按**TC/VC映射表**送进不同**虚拟通道**（VC就是独立车道，最多8条）；再由**VC仲裁**定端口内先取哪条道，Switch出口用**端口仲裁**定哪个入口先进。默认**严格优先级**让高编号VC永远先走，低优先级可能被**饿死**，需限制高优先级注入速率；也可分组或**WRR**轮询。等时业务靠**TBWRR**：100ns时隙×128阶段=**12.8μs**服务间隔。
- 🖼 **文中图片**（原文）：
  - https://mmbiz.qpic.cn/sz_mmbiz_png/4O9ciaNKw9nZ3wr5icW4K9T5fwJXSh26MSYwwvcvnnMsxYSZYDJnGiaw77QSfhkl3IyDaYArHwNBH40y94sgT9t04PcPQfLywLtgXKsVnDBpvc/640?wx_fmt=png
  - https://mmbiz.qpic.cn/mmbiz_png/4O9ciaNKw9nbupGbicDZBBhmjV4OPQ4qqzzvjD3afugb1SPZ1jPMpwmC9Wic3BqDvHHPic4UqXGAxG2G4bKXyLOlibq6bNnDiaZnmdBvJ7dFiaxSB4/640?wx_fmt=png
  - https://mmbiz.qpic.cn/sz_mmbiz_png/4O9ciaNKw9nYMnia1yykbvcmicOdDzZfV5UzN6fdNeQNPrefCcJz62ALoibJlRicPH9SRC6uHbHOOg6cvafs81AosRcvnJRQFIXotmPj8kSDoESg/640?wx_fmt=png
  - https://mmbiz.qpic.cn/sz_mmbiz_png/4O9ciaNKw9naR4z5ZiampTExdicV9hMGOJJ2mB2LOjH4xUUgyc9P0TkTYgCxIE8cAJcEaSFurY90thZDubdYe5Aiaj1Y7HZL3EQeiafYg9wOTCas/640?wx_fmt=png

### PCIe从0到1系列（十二）：事务排序（Ordering）—谁先谁后
- 📅 2026-12-15
- 🔗 https://mp.weixin.qq.com/s/QsJ-ioJXW2XACW_fWqgOMw
- 💡 **核心**：**PCIe排序**一半为**数据正确**、一半为防**死锁**
- ▍**要点**：
  - 1. 排序表按三类TLP组织：**Posted(P)**（MWr、Message，发完不管）、**Non-Posted(NP)**（MRd、配置/IO读写，一问一答）、**Completion(Cpl/CplD)**（回程应答）；坑在于「Posted不阻塞」≠「Posted一定先到」，它照样可能被流控卡在缓冲区里反而更慢。
  - 2. **表8-1**读法：列2~5是先前已发出的事务，行A~D是新到达的事务，问的是「行能否越过列」；取值只有三种——**No**（必须老实排队）、**Yes**（为**避免死锁**必须允许越过）、**Y/N**（可越过但不强制，留给弱排序/IDO）。
  - 3. 全表其实只有三条主线：**生产者/消费者规则**（A2a/B2a/C2a/D2a，后到事务不得越过先前Posted写）；**死锁避免**（A3/A4 Posted必须越过NP、D3/D4 Cpl必须越过NP、A5b桥中Posted越过Cpl）；**弱排序区**（B3~C5的Y/N格子）。另外D5a不同**Transaction ID**的Completion可互相越过，D5b相同ID必须保序以保证地址递增。
  - 4. **生产者/消费者模型**五元素：Producer、内存缓冲区、**Flag**、Consumer、**Status**，靠两个信号量握手轮转。出错场景是：数据MWr堵在交换机上游端口的**Posted流控缓冲区**，Flag的MWr却先送到，Consumer读到**旧数据**——靠**虚拟PCI桥**执行D2a规则避免，是验证必测场景（人为制造Posted拥塞看是否守住先写后读）。
  - 5. 三种松绑手段：**RO宽松排序**（TLP头DW0 Byte2 **bit5**，软件显式置1，允许Posted写重排到先前MWr/Message前，但MRd不能越过先前MWr，配置/IO/消息请求RO必须清零）；**弱排序**（按P/NP/Cpl分三个独立子缓冲区与流控，一个满不拖累另外两个）；**IDO基于ID排序**（DW0 **Byte1 bit2**，Requester ID/Completer ID不同即可重排，由**Device Control 2**使能，且只有使能位没有能力位，Completion可独立于Request启用IDO）。
  - 6. IDO有明确风险边界：端点只与**单一实体（RC）**通信时安全，与**多个代理**通信时不安全——设备先DMA写内存、再peer-to-peer写另一设备的flag、对方再DMA写同一内存，启用IDO后顺序无法保证；**控制流量**用RO同样不安全。
- ✅ **值得学**：排查乱序先回查**表8-1**落在哪个格子，是**No**还是**Y/N**，别急着报Bug。
- 📖 **深入解读**：把PCIe想象成一条高速公路，每个包（**TLP**）分三类：写请求发完就走（Posted）、读请求要等回程应答（Non-Posted）、应答包在路上往回跑（**Cpl**）。为什么不能「先来后到」随便走？两个灾难：**读到旧数据**（CPU先写标志位再读，读要是超车了逻辑就崩）和**死锁**（两个设备互发读、又互等对方回包，缓冲区一满全卡死）。PCIe 2.1把这些写进**表8-1**：列是先前发出的包，行是新到的包，格子只有三种答案——No必须排队、Yes为防死锁必须放行、Y/N不强制。地基是**生产者/消费者模型**，靠Flag和Status两个信号量握手，一旦乱序整条链就崩。强排序安全但一个包堵死一队，于是又给了**RO**、**弱排序**、**IDO**三种松绑手段，都要软件显式开启，用错场景反而会破坏一致性。
- 🖼 **文中图片**（原文）：
  - https://mmbiz.qpic.cn/mmbiz_png/4O9ciaNKw9nbom2z57f5BVp7plptQg8cQR2nND8kCa3EnRXmxez10m7KQQXkuPJucUibpVEg6Uz0tUoAGVXTDdVcezLkia3zg0iaEuMQow48Q9A/640?wx_fmt=png
  - https://mmbiz.qpic.cn/sz_mmbiz_jpg/4O9ciaNKw9nYPic46I5clXMNgTdMichDPgYkicnaiciaIU0FEw0CxhPR5rpgXlSurmCAXMA1STa3kZHyD8Kc5ZDmibcxVib4Rqm20UuDhUdP7ogOZUo/640?wx_fmt=jpeg
  - https://mmbiz.qpic.cn/sz_mmbiz_jpg/4O9ciaNKw9naC210AZoqgrQnVkdD8ibicWW6ic1icjAufribK0WfE5olZxHPicePDdpkGkzYpZdHIGxUUCLvOBU00CfwSPjrjkiaia2ia9l8wkXYiazQoM/640?wx_fmt=jpeg
  - https://mmbiz.qpic.cn/sz_mmbiz_jpg/4O9ciaNKw9nZeCjTokRVmbwtrialkU1LF7kBzqrTlxnJytCchjwQO0FWeh8qopOdfibPdJjsoJKamd2KasicH6nz10ssia27HZAzibia9tlGn34LfA/640?wx_fmt=jpeg

### PCIe从0到1系列（十三）：原子操作—读、改、写，谁都不许插队
- 📅 2026-12-15
- 🔗 https://mp.weixin.qq.com/s/lNDZKPAY8vsa1OSTDe1Iow
- 💡 **核心**：**PCIe原子操作**把**读-改-写**焊死在一次事务里
- ▍**要点**：
  - 1. 排序规则管的是**谁先谁后**，原子操作管的是**不可分割**：读旧值、改值、写回三步若被劈开，最终值既不是A要的也不是B要的，比读到旧数据严重得多；PCIe是**点对点串行**架构，没有老PCI的**总线锁**，所以Spec 3.0把**FetchAdd/Swap/CAS**下沉到硬件，由目标设备内部逻辑保证独占。
  - 2. 三条指令各有用途：**FetchAdd**读原值加数写回并返回原值（计数器、票据分配）、**Swap**换值返回原值（队列头尾指针）、**CAS**比较相等才写（无锁数据结构核心武器）；操作数有**32/64/128 bit**，到PCIe 5.0**只有CAS支持128位**，且返回值位宽与操作数相同、请求必须**自然对齐**。
  - 3. TLP层面：原子操作走**Non-Posted**的NP MRd，必须等**Completion**回来才算结束，而Completion携带的是**旧值O**不是新值sum——这是scoreboard最常见的踩坑点；CAS是**双数据段**（前半期望值C、后半交换值S），三种类型有独立Fmt/Type编码，完成者靠**length域+类型码**判断返回位宽。
  - 4. 能力与使能是两组寄存器且顺序不能反：先读**Device Capabilities 2**确认是否支持32/64/128位原子操作及路由能力，再写**Device Control 2**的bit7（**AtomicOp Requester Enable**）置1；还有**AtomicOp Egress Blocking**防止请求误发到不相关路由节点，否则会被当作**畸形包Malformed**处理；PCIe到**PCI/PCI-X桥**不支持原子操作，只能退回**Locked Transaction**。
  - 5. 三种路由场景：**RC→EP**（驱动原子更新网卡统计）、**EP→RC**（多张网卡对主机内存共享计数器FetchAdd）、**EP→EP**（peer-to-peer，需途经Switch支持原子路由）；前提是发送者、完成者及**途经所有交换节点**都具备原子能力，典型应用是**无锁Ring Buffer**、DPDK/SPDK/**RDMA**、GPU梯度累加与同步屏障、多队列NVMe指针更新。
  - 6. 验证四要点：scoreboard必须维护**镜像内存**按执行顺序预测旧值；必测**CAS不相等不写**但仍正常返回的分支；并发用例让两个EP同时各加1循环**1000次**、最终值应为**2000**；错误路径要返回**UR**且不改内存；断言写死'原子处理期间同一地址不得被二次访问'。
- ✅ **值得学**：验证原子操作别只跑happy path，用**并发激励+镜像内存**去证明它真的**不可分割**。
- 📖 **深入解读**：想象两块网卡同时给同一个计数器加1：普通做法是先读出来、在本地加一、再写回去。这三步之间只要有人插一脚，后写回的就把先写回的覆盖掉，内存里的值谁都不是。老PCI靠**总线锁**独占整条总线，但**PCIe是点对点架构**，不允许占着链路不放，于是Spec 3.0干脆把'读-改-写'压进**一次事务**，由目标设备内部保证不被打断——这就是**原子操作**。它走**Non-Posted**通道，回包给请求方的是**旧值**，软件借此实现**无锁队列**、分布式计数、GPU梯度累加。对验证工程师来说，单发一笔请求谁都'看起来正确'，必须构造**并发场景**加**镜像内存参考模型**，才能证明它真的不可分割。
- 🖼 **文中图片**（原文）：
  - https://mmbiz.qpic.cn/sz_mmbiz_png/4O9ciaNKw9nY9QNCGH9D7icK3rV7AHfP9U0Cu78EppPp6bDTbG5dzwlia4xH5creEiaGeHLuSFldQ9cjYmvEImhgSOTON9GyrPJEE3N6IrWI3xE/640?wx_fmt=png
  - https://mmbiz.qpic.cn/sz_mmbiz_png/4O9ciaNKw9nagUicYRtPjTdiaLFia4cXgkysclQhu8iah3QPXnWQ5HI1BoptHGNBuy9T0ya9ViaBVuuIlSzJAFX5ialMtrEFQ1EsNL0NvYcPbibe4PU/640?wx_fmt=png
  - https://mmbiz.qpic.cn/sz_mmbiz_png/4O9ciaNKw9nZBswicPSrHAgDhvv7f585KuNibGOpAEJc6yQ9l4ZEpKHR8vSxo9UOzmO2TaQrpkCvsMB6wy14FvTmCquPO1cmV8VcSXr877QNG4/640?wx_fmt=png
  - https://mmbiz.qpic.cn/sz_mmbiz_png/4O9ciaNKw9nYasdbXicA35177YpyGn9Uf3G8mI6cWW97IdX6Dd9Dty31Ws7WDDH1NoAmdEF9jdPIm7bn46OYAQe4yuCjK5MxCEpm8fGomnGnI/640?wx_fmt=png

### PCIe从0到1系列（十四）：复位—冷、温、热、功能级，把一切拉回起点
- 📅 2026-12-15
- 🔗 https://mp.weixin.qq.com/s/n4uztiks_FLWDAx3Zhwmtw
- 💡 **核心**：PCIe**复位**分四级：冷/温/热/**FLR**，范围逐级收窄
- ▍**要点**：
  - 1. 四种复位构成力度阶梯：**冷复位**（上电/断电重启，走**PERST#**边带信号，全设备全链路）、**温复位**（系统特定方式触发但不关主电源，规范未定义生成方式）、**热复位**（软件写寄存器，靠带内**TS1**传播）、**FLR**（只复位单个Function）；前三种合称**常规复位**，冷+温合称**基本复位**，FLR是**PCIe 2.0**才新增的。
  - 2. **粘性位（Sticky）**是初学者最容易漏的点：一组配置寄存器字段能跨复位保留，专用于把**错误现场**留到复位后给软件诊断。保持规则分三档——主电源与**Vaux**都在则保留；主电源掉了但Vaux还在仍保留；两者都丢才随其它状态清零。验证用例常在这里栽跟头。
  - 3. **热复位**由软件写桥控制寄存器的**Secondary Bus Reset**位（先写1再写0）发起，只有**Root Complex**和**Switch**才有这个寄存器；端口进入Recovery，在所有Lane上发**Symbol 5 的 Bit 0=1**的TS1并持续**2 ms**，收发双方最终都退回**Detect**重新训练。**Switch**会在上游收到热复位、数据链路层报**DL_Down**、或软件置位时，把热复位**广播到所有下游端口**；置位**Link Disable**禁用链路同样会触发下游热复位。
  - 4. **链路复位（Link Reset）**是最轻量的自愈机制：由**LTSSM状态机自动触发**（信号劣化、重传失败、流控违规等），只重做链路同步与速率/宽度协商，**BAR、Capability、中断配置全部保留**，无需重新枚举，只暂停报文收发。核心验证点是“复位后**配置不丢**”，与冷/热复位的“配置归零”形成鲜明对比。
  - 5. **FLR**用于单Function故障隔离、虚拟化迁移清数据、软件栈重建三类场景，是唯一要求**外部活动立即停止**的复位。发起前必须先查**Device Capabilities**里的FLR Capability位，再写**Device Control**的Initiate FLR；必须在**100 ms**内完成，且不影响粘性位、硬件初始化位和**Max_Payload_Size**等链路相关寄存器；为防丢失未完成拆分事务的跟踪，软件应先清**Command Register**并轮询**Transactions Pending**位。
  - 6. 复位退出有三个必背时限：退出后**20 ms**内必须开始链路训练；软件至少等**100 ms**才能发配置请求；设备须在**1.0 s（-0%/+50%）**内响应配置请求，否则判为损坏（该长延迟继承自PCI，给慢速EEPROM初始化留余量）。物理层还有**5 ms**内重新启用**接收端端接（ZRX-DIFF-DC 100 Ω）**的硬指标，否则对端Receiver Detect发现不了你。
- ✅ **值得学**：排障先定故障域再选复位级别：能用**链路复位**或**FLR**就别动**冷复位**。
- 📖 **深入解读**：把PCIe设备想象成一栋楼：**冷复位**是整栋拆了重盖，**温复位**是不断电重启总闸，**热复位**是软件隔空喊话让链路两端重来一遍，**FLR**只是给某个房间单独换锁。为什么要分这么细？因为复位选错的代价很实在——用冷复位会把本来健康的链路一起打断、重新枚举耗时最长；用FLR又可能清不干净、留下残留状态引发二次故障。规范还埋了两个关键细节：**粘性位**要跨复位保住错误现场，否则复位完就查不到刚才发生了什么；退出复位有**20 ms / 100 ms / 1.0 s**三个硬时限，软件早发一个配置请求就可能读错。搞清“范围”和“时序”，才能既快速恢复又不过度止损。
- 🖼 **文中图片**（原文）：
  - https://mmbiz.qpic.cn/mmbiz_png/4O9ciaNKw9nYOGbBud5rV0oev9C7nHWzuodu8w08wW0hXVQ2OPSic311BQsh84ibfJyYnICJOoJMOs0YbjdKic33mogAykFAWiaRFBdFrraicC4no/640?wx_fmt=png
  - https://mmbiz.qpic.cn/mmbiz_jpg/4O9ciaNKw9naTE7kpIZiaiaibAqS23m8ZHU4bgAK3jZ4l2VGgUtMAhBqwjESzSGa2FfDmqPFNMXBnKjDMxb5VgaYs7CQFqADnA85joicwaOBpMUY/640?wx_fmt=jpeg&from=appmsg
  - https://mmbiz.qpic.cn/mmbiz_png/4O9ciaNKw9nbAW23wq8kXg3S6KTIu3X8RpW5ATOwKd1xwVCfq94NNgdTXDfuqBPvh5Dic4uLXdhDkPK1xiapO34tnCohkkia7EfaXIVFianicHbnE/640?wx_fmt=png
  - https://mmbiz.qpic.cn/mmbiz_png/4O9ciaNKw9nYnicXrlKjcgq1MNTyiazZJhtuQyRZ3Nz5SO5OicFdISFeYP5NUm58kpl8sIQjJDDMmHRYRTic335RHKhiciagQ9T6FjiaM9cF1quQXzQ/640?wx_fmt=png

### PCIe从0到1系列（十五）：ACK/NAK协议--数据链路层的可靠传输机制
- 📅 2026-12-15
- 🔗 https://mp.weixin.qq.com/s/Tm6YahbMpKLxthkzKhQiGA
- 💡 **核心**：**LCRC+序列号+重放**让PCIe链路做到TLP不丢不重不乱序
- ▍**要点**：
  - 1. 可靠性起点：每个TLP都附加**32位LCRC**检错码和**12位序列号**，接收端**先验LCRC再查序列号**；规范要求误码率不高于**10⁻¹²**，但速率越高，单个比特翻转就足以毁掉整包，重传因错误多为**瞬时事件**而极有效。
  - 2. 发送端五件套：**NEXT_TRANSMIT_SEQ**计数器（12位，到**4095**后回绕到0）、**LCRC生成器**（覆盖含序列号在内的所有字段）、**重放缓冲区**（存副本，大小由厂商自定，规范不指定）、**REPLAY_TIMER**看门狗、**ACKD_SEQ**寄存器；两者差值绝不允许超过**2048**（半程），否则事务层停止接单并报协议错误。
  - 3. Ack可合并、Nak仍报'最后一个好包'：收到**Ack 5**意味着≤5的TLP全部成功，可一次清除多个副本；收到**Nak 9**同样先清掉≤9的包，再从**第10包**起按序重放，因此Nak也可能带来正向进展。
  - 4. 接收端序列号三种判定：等于**NEXT_RCV_SEQ(NRS)**→接受并递增；早于NRS→视为**重复包**静默丢弃并回Ack（NRS-1）；晚于NRS→**乱序**丢弃并调度Nak。**NAK_SCHEDULED**置位期间不得再发第二个Nak，防止无限重放循环。
  - 5. 定时器兜底：**REPLAY_TIMER**超时即重传缓冲区全部内容；**REPLAY_NUM**是2位计数器，从**11b回滚到00b**代表同一组TLP四次尝试全败，数据链路层会强制物理层**LTSSM重新训练链路**。接收端用**AckNak_LATENCY_TIMER**决定Ack合并窗口。
  - 6. DLLP自身也有**16位CRC**，校验失败的Ack/Nak直接丢弃、**没有重传机制**，只能等下一次正确确认恢复同步；**AckNak_Seq_Num = NRS-1**，复位后首个序列号0的TLP若失败，Nak序号为**全1**。
- ✅ **值得学**：排查PCIe链路不稳，先分清是**LCRC**错、**NRS**乱序还是**REPLAY_TIMER**超时，再定位根因。
- 📖 **深入解读**：把PCIe链路想成一条会掉件的传送带：规范要求误码率低于**10⁻¹²**，但速率越高，一个比特翻转就可能报废整包。于是数据链路层给每个TLP贴两张标签——**12位序列号**和**32位LCRC**，发出前先把副本存进**重放缓冲区**。接收端像验货员，先验CRC再核对序号：对得上就放行，缺号或错序就回**Nak**，平时则攒几个再合并成一个**Ack**省带宽。发送端收到Ack就删副本，收到Nak就从下一个包起重放；迟迟等不到确认，**REPLAY_TIMER**兜底重传，连续**4次**失败则由**REPLAY_NUM**触发链路重新训练。搞懂这条链条，就懂了PCIe为何能在高速串行链路上做到不丢、不重、不乱序。
- 🖼 **文中图片**（原文）：
  - https://mmbiz.qpic.cn/mmbiz_jpg/4O9ciaNKw9nZENibxjhibQedbmZBfcsJfibLfYAnJBLSI99K2vA9kOa6eFPicibUmYYLlmMG1bwkubsYUnfNuwp9s0gEgfLbya812cl1J1sXuuph4/640?wx_fmt=jpeg
  - https://mmbiz.qpic.cn/sz_mmbiz_jpg/4O9ciaNKw9nYmT4ESbDibQMz1mMs6KJ7EsD3V9YG7uyeuiaNEyJkX0nTZYeso3pYyjtjfJwIu9fsQthEqe9cYZ4VelHkgfbMxiaAhGrkVQe3j7A/640?wx_fmt=jpeg
  - https://mmbiz.qpic.cn/sz_mmbiz_jpg/4O9ciaNKw9naAzWXEl94DD9hKEibHCo6yO79qmdht5gsAaR8ibJsCrn1GQfNOFOnZ0h0TtFgsSfiaWAoO7tQ8Ma2lawwAyswice2nNjR1JmZxOVk/640?wx_fmt=jpeg
  - https://mmbiz.qpic.cn/mmbiz_jpg/4O9ciaNKw9nbtrEpakqEpkarhBibMso3XY9uqGYSMWsdBbkrwIZkNxeNNj8ibRICaBjgu1KavSmiaw68frVCoPL8nzbWibTuO6ianfTqlzV6BjtxQ/640?wx_fmt=jpeg

