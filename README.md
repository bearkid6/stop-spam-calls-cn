# 骚扰电话与个人信息减害手册

给被营销电话、催收电话或垃圾短信打扰，或者担心自己的号码被拿去联系的普通人。网站按骚扰从哪里来列出可以做的步骤，汇总已经核对过的官方渠道，并在浏览器里生成三份文书草稿：要求删除个人信息、要求停止营销并撤回同意、向受理机构投诉。

在线阅读和生成文书：**<https://bearkid6.github.io/stop-spam-calls-cn/>**

这是民间整理的手册，不是政府网站，也不是法律意见。它不能保证电话会停。

核对日期：**2026-12**（逐条打开官方页面的日期为 **2026-12-17**）。来源和未能核实的项目见 [来源与核对](https://bearkid6.github.io/stop-spam-calls-cn/sources.html)。

## 能做什么

- 区分五类情况：注册过的商家或 App、贷款和催收、不认识的推销、疑似诈骗、短信。每类按顺序写了步骤。
- 列出中国移动、中国电信、中国联通的「骚扰电话拒接」开通方式，12321 举报，工信部指导的「一证通查」，电信用户申诉受理中心，iPhone 和华为、小米、OPPO、vivo 已核对到的拦截设置，以及 110 / 96110。
- 依据《个人信息保护法》第 44 至 47 条、第 50 条，以及第 13、15、16、24、60、65 条的官方原文，生成措辞保守的文书。法条附在文末。
- 写明做不到的事：黑灰产很可能不回信；不要买“删数据”服务；诈骗打 110。

## 不能做什么

- 不能从别人的数据库里删除你的号码，也不能保证骚扰停止。
- 不能代替报警，不能追回已经转出的钱。
- 不能把没核对到的菜单、热线和短信代码写成事实。核对不到的写在「未能核实」。
- 不收集你在文书里填写的姓名、号码和经过。这些内容只在你的浏览器里拼成文字，没有上传，没有统计，也没有外部字体或脚本。

## 快速上手

1. 打开 [网站首页](https://bearkid6.github.io/stop-spam-calls-cn/)。
2. 对方如果在要你转账、要验证码，或自称公检法：拨打 **110**。只是拿不准，拨打 **96110**。接到 96110 的预警来电应接听。
3. 打开 [按来源处理](https://bearkid6.github.io/stop-spam-calls-cn/playbooks.html)，选最接近的一类，从上往下做。
4. 给自己的号码开通运营商拦截：移动用户把 `KTFSR` 发到 10086，电信用户把 `KTFSR` 发到 10001，联通用户拨打 10010。这是 2023 年公开说明里的免费服务，菜单若已改版，以客服为准。
5. 到 [12321](https://12321.cn/) 举报。垃圾短信不要改原文。
6. 只有在你知道对方机构名称时，才使用 [文书生成](https://bearkid6.github.io/stop-spam-calls-cn/generator.html)。生成后自己复制到对方的官方邮箱、客服或受理网站。本站不会发送。

## 目录

| 页面 | 内容 |
| --- | --- |
| [首页](https://bearkid6.github.io/stop-spam-calls-cn/) | 能做什么、不能做什么、从哪一类开始 |
| [按来源处理](https://bearkid6.github.io/stop-spam-calls-cn/playbooks.html) | 五类骚扰的操作清单 |
| [官方渠道](https://bearkid6.github.io/stop-spam-calls-cn/channels.html) | 运营商、举报、查询、申诉、手机设置、110 / 96110 |
| [文书生成](https://bearkid6.github.io/stop-spam-calls-cn/generator.html) | 在浏览器里生成三份草稿，可复制、可下载 |
| [法条](https://bearkid6.github.io/stop-spam-calls-cn/laws.html) | 所引条款的原文 |
| [局限性](https://bearkid6.github.io/stop-spam-calls-cn/limitations.html) | 黑灰产、债务记录、付费服务和过期渠道 |
| [来源与核对](https://bearkid6.github.io/stop-spam-calls-cn/sources.html) | 全部官方链接、核对日期、未能核实的项目 |

仓库里的对应文件：

- `data/playbooks.json`：操作清单
- `data/channels.json`：渠道
- `data/laws.json`：法条原文
- `data/templates.json`：文书段落
- `data/sources.json`：来源和未核实项
- `data/limitations.json`：局限性
- `docs/`：构建出来的网站，供 GitHub Pages 使用
- `site/`：样式、生成器脚本和图标
- `scripts/build.py`：把数据生成网页

## 贡献

渠道和菜单会变。发现官方页面和这里不一致，或要补充一个官方入口，请看 [CONTRIBUTING.md](CONTRIBUTING.md)，并用仓库里的 issue 模板：

- 报告渠道失效或信息过期
- 建议新渠道

改 `data/` 之后运行：

```bash
python3 scripts/build.py
node scripts/test_generator.mjs
python3 scripts/build.py --check
```

请同时提交 `data/` 和重新生成的 `docs/`。不要只改网页成品。

## 许可

- **代码**（脚本、样式、生成器、页面版式）使用 [MIT 许可证](LICENSE)。版权所有 (c) 2026 撸撸黄。
- **手册正文**（说明、清单、局限性和文书模板，不含法律法规原文）使用 [CC BY 4.0](LICENSE-CC-BY-4.0.md)。转载请署名并链接本仓库，标明是否修改。
- 法条以中国人大网、中国政府网公布的文本为准，不属于本仓库新增的著作权。

分开授权，是为了让说明文字可以被学校、媒体和家属转发，同时让代码保持 MIT。详见 [NOTICE](NOTICE)。

## 免责声明

文书模板是供本人修改后自行发送的草稿，不是律师函，不是法律意见，也没有任何机关的效力。法条能否用在你的事情上，由个人信息处理者和有权机关判断。

《个人信息保护法》没有要求对方删除依法必须保存的合同或业务记录。保存期限未满，或技术上难以删除的，对方应停止除此之外的处理，而不是销毁全部档案。

骚扰来自黑灰产时，删除请求很可能无人理会。不要为此向任何个人或公司付费。遇到诈骗，拨打 110；疑似诈骗的咨询和线索，拨打 96110。

## 网站怎么发布

GitHub Pages 使用 **main 分支的 `/docs` 目录**。构建结果已经放在 `docs/`，不依赖外部 CDN。仓库设置里需要选择：

Settings → Pages → Build and deployment → Source：**Deploy from a branch** → Branch：**main** → Folder：**/docs** → Save。

如果维护者还没选过这一项，网页地址会暂时打不开。选好之后，地址是 <https://bearkid6.github.io/stop-spam-calls-cn/>。
