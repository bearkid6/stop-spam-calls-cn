(function (root) {
  "use strict";

  var EMPTY = "（未填写）";

  function todayText(date) {
    var d = date || new Date();
    return d.getFullYear() + "年" + (d.getMonth() + 1) + "月" + d.getDate() + "日";
  }

  function clean(value) {
    return String(value == null ? "" : value).replace(/\r\n/g, "\n").trim();
  }

  function orEmpty(value) {
    var text = clean(value);
    return text ? text : EMPTY;
  }

  function contactLine(orgContact) {
    var text = clean(orgContact);
    return text ? "对方联系方式：" + text : "对方联系方式：" + EMPTY;
  }

  function valuesFromForm(raw) {
    return {
      org: orEmpty(raw.org),
      authority: orEmpty(raw.authority),
      user_name: orEmpty(raw.user_name),
      user_phone: orEmpty(raw.user_phone),
      user_other: orEmpty(raw.user_other),
      numbers: orEmpty(raw.numbers),
      when: orEmpty(raw.when),
      facts: orEmpty(raw.facts),
      relation: orEmpty(raw.relation),
      prior: orEmpty(raw.prior),
      date: orEmpty(raw.date),
      org_contact_line: contactLine(raw.org_contact)
    };
  }

  function fill(text, values) {
    return text.replace(/\{\{([a-z0-9_]+)\}\}/g, function (_, key) {
      return Object.prototype.hasOwnProperty.call(values, key) ? values[key] : EMPTY;
    });
  }

  function lawAppendix(template, lawsById) {
    var lines = ["附：本函所引法条原文", "以下按官方公布文本摘录。适用与否由收件人及有权机关判断，本函作者不对此作出法律结论。"];
    (template.law_ids || []).forEach(function (id) {
      var article = lawsById[id];
      if (!article) return;
      lines.push(article.number + " " + article.text);
    });
    return lines.join("\n\n");
  }

  function renderLetter(template, lawsById, raw) {
    var values = valuesFromForm(raw);
    var body = (template.blocks || []).map(function (block) {
      return fill(block, values);
    }).join("\n\n");
    return body + "\n\n" + lawAppendix(template, lawsById) + "\n\n（文书完。这是填写人自行生成的草稿，不是法律意见。）";
  }

  function problems(template, raw) {
    var list = [];
    if (!template) list.push("请先选择一种文书。");
    if (template && (template.id === "delete" || template.id === "withdraw") && !clean(raw.org)) {
      list.push("请填写对方机构名称。不知道名称时，先不要发这封信。");
    }
    if (template && template.id === "complaint" && !clean(raw.authority)) {
      list.push("请填写收件单位，例如 12321 网络不良与垃圾信息举报受理中心。");
    }
    if (template && template.id === "complaint" && !clean(raw.org) && !clean(raw.numbers)) {
      list.push("请至少填写被投诉人，或填写涉及的号码。");
    }
    if (!clean(raw.facts)) list.push("请用几句话写清发生了什么。");
    return list;
  }

  function sensitiveWarnings(text) {
    var warnings = [];
    if (/\d{6}(?:19|20)\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])\d{3}[\dXx]/.test(text)) {
      warnings.push("文中有一串像居民身份证号的 18 位号码。请删掉后再复制。");
    }
    var compact = text.replace(/[ \u3000-]/g, "");
    if (/(?:^|[^\d])\d{16,19}(?!\d)/.test(compact)) {
      warnings.push("文中有一长串数字（16 至 19 位），可能是银行卡号或证件号。请删掉后再复制。");
    }
    return warnings;
  }

  function safeFileName(template, raw) {
    var day = clean(raw.date).replace(/[^\d]/g, "");
    if (day.length < 8) {
      var d = new Date();
      day = String(d.getFullYear()) + String(d.getMonth() + 1).padStart(2, "0") + String(d.getDate()).padStart(2, "0");
    }
    return (template.title || "文书") + "-" + day + ".txt";
  }

  var api = {
    todayText: todayText,
    clean: clean,
    renderLetter: renderLetter,
    problems: problems,
    sensitiveWarnings: sensitiveWarnings,
    safeFileName: safeFileName
  };

  root.StopSpamDocs = api;

  if (typeof document === "undefined") return;

  document.addEventListener("DOMContentLoaded", function () {
    var holder = document.getElementById("doc-data");
    var form = document.getElementById("letter-form");
    if (!holder || !form) return;
    var data = JSON.parse(holder.textContent);
    var lawsById = {};
    (data.laws || []).forEach(function (article) { lawsById[article.id] = article; });
    var templates = data.templates || [];
    var byId = {};
    templates.forEach(function (item) { byId[item.id] = item; });

    var preview = document.getElementById("preview");
    var errors = document.getElementById("form-errors");
    var warnings = document.getElementById("form-warnings");
    var copyBtn = document.getElementById("copy-letter");
    var downloadBtn = document.getElementById("download-letter");
    var clearBtn = document.getElementById("clear-form");
    var status = document.getElementById("form-status");
    var whenBox = document.getElementById("template-when");
    var dateInput = document.getElementById("date");
    var authorityField = document.getElementById("authority-field");
    var priorField = document.getElementById("prior-field");
    if (dateInput && !dateInput.value) dateInput.value = api.todayText();

    function selectedTemplate() {
      var chosen = form.querySelector('input[name="template"]:checked');
      return chosen ? byId[chosen.value] : templates[0];
    }

    function rawValues() {
      var out = {};
      ["org", "org_contact", "authority", "user_name", "user_phone", "user_other", "numbers", "when", "facts", "relation", "prior", "date"].forEach(function (name) {
        var el = form.elements[name];
        out[name] = el ? el.value : "";
      });
      return out;
    }

    function refresh() {
      var template = selectedTemplate();
      var raw = rawValues();
      if (authorityField) authorityField.hidden = !template || template.id !== "complaint";
      if (priorField) priorField.hidden = !template || template.id !== "complaint";
      if (whenBox && template) whenBox.textContent = template.when || "";
      var letter = template ? api.renderLetter(template, lawsById, raw) : "";
      preview.textContent = letter;
      var issueList = api.problems(template, raw);
      var sense = api.sensitiveWarnings(letter);
      errors.innerHTML = "";
      warnings.innerHTML = "";
      issueList.forEach(function (item) {
        var li = document.createElement("li");
        li.textContent = item;
        errors.appendChild(li);
      });
      sense.forEach(function (item) {
        var li = document.createElement("li");
        li.textContent = item;
        warnings.appendChild(li);
      });
      var agreed = form.elements.ack && form.elements.ack.checked;
      var blocked = issueList.length > 0 || sense.length > 0 || !agreed;
      copyBtn.disabled = blocked;
      downloadBtn.disabled = blocked;
      status.textContent = "";
    }

    form.addEventListener("submit", function (event) {
      event.preventDefault();
      refresh();
    });
    form.addEventListener("input", refresh);
    form.addEventListener("change", refresh);

    copyBtn.addEventListener("click", function () {
      var text = preview.textContent;
      function done() {
        status.textContent = "已复制到剪贴板。请粘贴到对方的官方邮箱、客服或受理网站，本页不会替你发送。";
      }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(done).catch(function () {
          status.textContent = "浏览器没有允许写入剪贴板。请长按正文手动复制。";
        });
      } else {
        status.textContent = "当前浏览器不能自动复制。请长按正文手动复制。";
      }
    });

    downloadBtn.addEventListener("click", function () {
      var template = selectedTemplate();
      var text = "\uFEFF" + preview.textContent;
      var blob = new Blob([text], { type: "text/plain;charset=utf-8" });
      var url = URL.createObjectURL(blob);
      var link = document.createElement("a");
      link.href = url;
      link.download = api.safeFileName(template, rawValues());
      document.body.appendChild(link);
      link.click();
      link.remove();
      URL.revokeObjectURL(url);
      status.textContent = "已开始下载文本文件，内容只保存在这台设备上。";
    });

    clearBtn.addEventListener("click", function () {
      form.reset();
      if (dateInput) dateInput.value = api.todayText();
      var first = form.querySelector('input[name="template"]');
      if (first) first.checked = true;
      refresh();
      status.textContent = "已清空本页填写的内容。浏览器没有保存它们。";
    });

    refresh();
  });
})(typeof globalThis !== "undefined" ? globalThis : this);
