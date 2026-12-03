# Drawio Visuals Skill

[English](README.md) · [Skill 主入口](SKILL.md) · [Apache-2.0](LICENSE)

用 Agent 绘制可编辑的 Draw.io 架构图、流程图和状态机。默认交付每页 PNG 和一份内含原生图档的 HTML 预览。评审时发现流程漏了一步，可以直接打开图，插入节点、接上箭头，继续用同一份图讨论。

[在 Draw.io 中打开两页电商示例](https://app.diagrams.net/#Uhttps%3A%2F%2Fraw.githubusercontent.com%2Fhenry867%2Fdrawio-visuals-skill%2Fmain%2Fexamples%2Fecommerce-order.drawio) · [查看可编辑源文件](examples/ecommerce-order.drawio)

![电商下单与履约流程](docs/images/commerce-checkout.png)

## 拿到图以后，可以做什么？

| 想做什么 | 怎么操作 |
|---|---|
| **手动精修** | 在 HTML 预览中点 **Edit a copy**，官方 Draw.io 网页编辑器会打开整份图册。可以移动某个节点、修改文字、重连箭头。保存后会下载一份以 `-edited.drawio` 结尾的副本，既可再次打开，也可交给 Agent 接着改。 |
| **快捷打印或另存 PDF** | 在 Draw.io 编辑器中按 **Ctrl+P**（Windows）或 **⌘P**（macOS），也可选 **文件 → 打印**。选择全部页面或指定页码、设置缩放，再在系统对话框中选择打印机或另存为 PDF。[Draw.io 打印说明](https://www.drawio.com/docs/manual/export/print-diagram/) |
| **让同事直达某一页** | 从共享的 HTML 预览中复制标签页链接。例如电商示例的 `#page=order-lifecycle` 会直接打开订单状态机。链接使用原生页面 ID，调整页序后仍指向同一页。 |
| **断网查看整本图册** | 每页 PNG 都嵌入预览后，发送一份 HTML 即可。断网也能点标签切页，默认整页适配，点图可查看原始尺寸。需要离线编辑时，用 Draw.io Desktop 打开原生图档。 |

## 核心能力

- **按内容选图**：优先遵循用户指定的类型、符号和方向；未指定时，根据要解释的问题选择 UML 或非 UML 图式，不默认画流程图或泳道图。
- **默认让图形承担表达**：新建流程、管线、泳道、生命周期和架构链路图时，即使只说“画流程图”，也默认使用可编辑的具体对象和可见变化，不等待额外要求“具象化”。保留规范符号、忠实重建和局部编辑的范围；纯文字步骤矩形不是默认结果。
- **先选择表达，再扩展绘图**：优先用对象与动作，抽象概念尝试用分组、对比、边界、时序等视觉模型；用简短的角色、动作和状态标签消除歧义，复杂含义再补充说明。先检查代表性图形，再扩展全图；分别记录语义表达、布局和预览验收，避免只给文字换外框。
- **12 个起始构件，能力不限于此**：页面、文件、消息、队列、处理器、存储、文档块、结构化记录、向量、人工审阅、条件判断和通知。内置构件的标题、字段、示例文字、状态、页面名和提示统一使用英文；实际生成图按用户要求或源材料语言调整。Agent 先查构件索引、读取相关原生文件，再选择直接复用、改造组合，或参考构件的结构、细节、状态和连接方式生成新对象。这些是可复用的起点，不是全部图形类型。
- **原生文件操作**：检查、查询、补丁修改、页面管理和不可覆盖的新版本输出。
- **验证与交付**：检查布局和显式流程连通性，通过 Draw.io Desktop 或官方 Web 渲染，默认交付 PNG 和 HTML。
- **离线预览**：HTML 可嵌入每页已验证的 PNG；在线预览支持组合对象的悬停说明和编辑副本。

优先参考[动作与状态表达对比](docs/images/readable-scene-comparison.png)：同一库存的占用前后、买家与卖家的退款方向、客户收货，以及明确的订单与事件存储。[可编辑源文件](examples/readable-scene-comparison.drawio)展示通用符号与短文字如何配合。此前的[组件构造](docs/images/component-comparison.png)和[数据表达](docs/images/data-component-comparison.png)对比保留为构造参考。

## 安装

将仓库克隆到你的 Agent 的 skills 目录下，文件夹名保留为 `drawio-visuals-skill`，并保留内部目录结构：

```bash
git clone https://github.com/henry867/drawio-visuals-skill.git /path/to/your/skills/drawio-visuals-skill
```

通过 Agent 自身的 Skill 发现机制加载，或让它读取 `SKILL.md`。如果宿主支持 `$` 形式的 Skill 调用：

```text
使用 $drawio-visuals-skill 梳理这条文档入库链路。
根据内容选择合适的图式，展示数据如何变化，
交付经过渲染检查的图片和可离线查看的 HTML。
```

不依赖 MCP 服务。`agents/openai.yaml` 是可选的宿主显示信息；指导、构件和 Python CLI 也可独立使用。

## 环境要求

文件操作、布局/连通性检查和 HTML 生成需要 **Python 3.10+**，Python 工具只使用标准库。

Desktop 导出需要安装 Draw.io Desktop，目前提供 macOS、Linux 检测。没有 Desktop 时，可以由 Agent 使用可用的浏览器工具，通过官方 Viewer/Web 完成预览或导出。工具不会自动安装 Desktop 或浏览器，也不实现自定义渲染器、自动布局引擎。

离线查看 HTML 时，需要生成预览时为每页传入已验证的 PNG。离线图片不提供悬停说明或 Web 编辑。

## 快速使用

在仓库根目录运行：

```bash
python3 scripts/drawio_file.py inspect examples/ecommerce-order.drawio
python3 scripts/drawio_file.py check-layout examples/ecommerce-order.drawio
python3 scripts/drawio_file.py check-topology examples/ecommerce-order.drawio \
  --page-id checkout-flow --start checkout \
  --terminal delivered --terminal notify_customer --terminal rejected \
  --terminal cancelled --terminal refunded --terminal order_db \
  --expect-edge event_queue fulfillment \
  --expect-edge event_queue notify_customer --require-connected
```

安装 Desktop 后，可导出新图片和 HTML：

```bash
mkdir outputs
python3 scripts/drawio_file.py render examples/ecommerce-order.drawio \
  --page-index 0 --output outputs/commerce-v001-page-01.png
python3 scripts/drawio_file.py render examples/ecommerce-order.drawio \
  --page-index 1 --output outputs/commerce-v001-page-02.png
python3 scripts/drawio_file.py preview examples/ecommerce-order.drawio \
  --output outputs/commerce-v001.html \
  --fallback-png outputs/commerce-v001-page-01.png \
  --fallback-png outputs/commerce-v001-page-02.png
```

后续写入选择新的输出文件名，输入文件不会被覆盖。未提供 fallback PNG 的 HTML 依赖联网加载官方 Viewer。

## 示例

新的电商示例包含两张互补视图，默认图中文字均为英文：

1. **具象化订单流程**（上图）：库存预占、支付、订单与 Outbox 原子提交、消息队列、履约与通知扇出，以及库存不足、支付失败、重试、死信队列、人工处理和退款补偿。
2. **订单状态机**（下图）：描述同一订单从确认到履约、发货、送达、取消、重试和退款的状态变化，在状态边界内用库存托盘、支付卡、订单与消息、装箱、载货货车、签收和退款画面表达变化，同时保留状态和转移的语义。

![订单状态机](docs/images/commerce-lifecycle.png)

示例是虚构策略，不是生产模板。订单确认、发货、送达分别表示不同阶段，独立通知也不等于订单已完成。支付卡、库存托盘、包裹和货车展示了目录之外图形的组合方法。

原生文件：[电商流程与状态机](examples/ecommerce-order.drawio)、[英文构件图谱](examples/components-en.drawio)。

## 指导与验证

- [选图规则](references/diagram-selection.md)：从用户要理解的问题选择呈现方式。
- [具象化方法](references/visual-storytelling.md)：对象、结构、动作、变化、归属与构件复用。
- [布局检查](references/layout-authoring.md)、[连通性检查](references/topology.md)、[导出和预览](references/authoring.md)。

运行自动校验：

```bash
python3 -m unittest discover -s tests -v
```

自动校验覆盖构件、引用、显式流程路径、版本保护、禁止覆盖、XML 拒绝和离线预览打包。新增的 `EDGE_LABEL_ENDPOINT_OVERLAP_RISK` 会提示连接线标签侵入两端图形安全间距的风险。Skill 要求为完整标签预留空间，通过增加间距、合理换行或调整位置解决，并检查实际渲染边界；仍有标签重叠时不能标记为 `ready`。

这些检查不能替代实际绘制行为和官方渲染结果的视觉检查。修改绘制指导时，使用[行为回归案例](tests/behavioral-cases.md)让全新 Agent 在没有“图形化”提示的请求下绘制，再检查官方渲染；同时检查规范类图和局部编辑是否仍保留语义与范围。`check-layout` 返回 `indeterminate` 时仍需检查渲染；没有连线碰撞也不等于文字已经易读。

在线交互依赖 `viewer.diagrams.net`；Web 编辑和 SVG 导出使用 `embed.diagrams.net`，会将图内容发送到对应官方服务。需要离线工作时使用 Desktop 和 PNG fallback。

## 许可证与贡献

采用 [Apache-2.0](LICENSE)，保留现有 [NOTICE](NOTICE) 和上游归属。上游参考为 [JGraph drawio-mcp](https://github.com/jgraph/drawio-mcp/tree/14b318b19cc37b159f841227b9d11fbd18ce18ea) 与 [next-ai-draw-io](https://github.com/DayuanJiang/next-ai-draw-io/tree/be8f26d6b17c4a1baafb78be19bb689398b8b721)。

欢迎补充原生构件、选图方法和有证据的修复。请保持修改聚焦，运行测试；涉及图形变化时附上官方渲染结果。这个项目不是 JGraph 或 OpenAI 的官方发行版。
