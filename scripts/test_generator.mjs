import { readFileSync } from "node:fs";

const code = readFileSync(new URL("../site/js/generator.js", import.meta.url), "utf8");
new Function(code)();
const api = globalThis.StopSpamDocs;
if (!api) throw new Error("生成器没有挂到页面对象上");

const laws = JSON.parse(readFileSync(new URL("../data/laws.json", import.meta.url), "utf8"));
const templates = JSON.parse(readFileSync(new URL("../data/templates.json", import.meta.url), "utf8"));
const byId = Object.fromEntries(laws.articles.map((article) => [article.id, article]));

const deletion = templates.templates.find((item) => item.id === "delete");
const letter = api.renderLetter(deletion, byId, {
  org: "示例商场",
  facts: "每周来电推销课程，要求我留下手机号。",
  user_name: "张",
  numbers: "01012345678",
  when: "2026年11月",
  relation: "曾经注册、购买或留下过联系方式",
  date: "2026年12月17日",
  user_phone: "13800000000",
});

const checks = [
  ["机构名称", letter.includes("示例商场")],
  ["删除权条款", letter.includes("第四十七条")],
  ["知情权条款", letter.includes("第四十四条")],
  ["没有未替换的空位", !letter.includes("{{")],
  ["写明不是法律意见", letter.includes("不是法律意见")],
  ["写明保存期限例外", letter.includes("保存期限未届满")],
];
for (const [name, ok] of checks) {
  if (!ok) throw new Error("文书检查失败：" + name);
}

const idWarnings = api.sensitiveWarnings("号码 110101199003078875");
if (!idWarnings.length) throw new Error("没有拦住身份证号");

const cardWarnings = api.sensitiveWarnings("卡号 6222021234567890123");
if (!cardWarnings.length) throw new Error("没有拦住长数字");

const phoneOnly = api.sensitiveWarnings("手机 13800138000");
if (phoneOnly.length) throw new Error("普通手机号被误拦");

const missing = api.problems(deletion, { org: "", facts: "" });
if (missing.length < 2) throw new Error("必填项没有报出来");

const complaint = templates.templates.find((item) => item.id === "complaint");
const complaintProblems = api.problems(complaint, { org: "", facts: "有人每天打", numbers: "" });
if (!complaintProblems.some((item) => item.includes("收件单位"))) {
  throw new Error("投诉稿没有要求收件单位");
}

if (!api.safeFileName(deletion, { date: "2026年12月17日" }).endsWith(".txt")) {
  throw new Error("下载文件名不正确");
}

console.log("generator ok");
