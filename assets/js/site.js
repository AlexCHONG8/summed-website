/* Summed Medtech — site.js (nav dropdown + burger + contact form) */

function contactLabels() {
  var lang = (document.documentElement.getAttribute('lang') || 'en').toLowerCase();
  if (lang.indexOf('zh') === 0) {
    return {subjectPrefix: '项目咨询', name: '姓名', company: '公司', email: '邮箱', message: '留言'};
  }
  if (lang.indexOf('ru') === 0) {
    return {subjectPrefix: 'Запрос по программе', name: 'Имя', company: 'Компания', email: 'Email', message: 'Сообщение'};
  }
  return {subjectPrefix: 'Program inquiry', name: 'Name', company: 'Company', email: 'Email', message: 'Message'};
}

function composeContactPayload(data) {
  var labels = contactLabels();
  var body = labels.name + ': ' + data.name +
    '\n' + labels.company + ': ' + data.company +
    '\n' + labels.email + ': ' + data.email +
    '\n\n' + labels.message + ': ' + data.message.slice(0, 1500);
  var subject = labels.subjectPrefix + ' — ' + data.company;
  return {
    subject: subject,
    body: body,
    mailto: 'mailto:bd@summed-medtech.com?subject=' +
      encodeURIComponent(subject) + '&body=' + encodeURIComponent(body)
  };
}

function composeContactMailto(data) {
  return composeContactPayload(data).mailto;
}

function composeContactMessage(data) {
  var payload = composeContactPayload(data);
  return 'Subject: ' + payload.subject + '\n\n' + payload.body;
}

function contactFormFields() {
  return {
    name: document.getElementById('cf-name'),
    company: document.getElementById('cf-company'),
    email: document.getElementById('cf-email'),
    message: document.getElementById('cf-message')
  };
}

function contactFormErrors() {
  return {
    name: document.getElementById('cf-name-err'),
    company: document.getElementById('cf-company-err'),
    email: document.getElementById('cf-email-err'),
    message: document.getElementById('cf-message-err')
  };
}

function collectContactForm() {
  var fields = contactFormFields();
  var errors = contactFormErrors();
  var ok = true;
  Object.keys(fields).forEach(function (k) {
    var valid = fields[k] && fields[k].value.trim() !== '';
    if (k === 'email' && valid) {
      valid = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(fields[k].value.trim());
    }
    if (errors[k]) errors[k].hidden = valid;
    if (!valid) ok = false;
  });
  if (!ok) return null;
  return {
    name: fields.name.value.trim(),
    company: fields.company.value.trim(),
    email: fields.email.value.trim(),
    message: fields.message.value.trim()
  };
}

function submitContactForm(form) {
  var data = collectContactForm();
  if (!data) return false;
  window.location.href = composeContactMailto(data);
  return true;
}

function copyText(text, onSuccess, onError) {
  function fallback() {
    var ta = document.createElement('textarea');
    ta.value = text;
    ta.setAttribute('readonly', '');
    ta.style.position = 'fixed';
    ta.style.top = '-1000px';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    var ok = false;
    try { ok = document.execCommand('copy'); } catch (e) { ok = false; }
    document.body.removeChild(ta);
    if (ok) onSuccess(); else onError();
  }
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(text).then(onSuccess, fallback);
  } else {
    fallback();
  }
}

function setCopyStatus(el, text) {
  if (el) el.textContent = text;
}

(function () {
  'use strict';

  var header = document.querySelector('.site-header');
  if (!header) return;

  var burger = header.querySelector('.burger');
  if (burger) {
    burger.addEventListener('click', function () {
      header.classList.toggle('nav-open');
      burger.setAttribute('aria-expanded', header.classList.contains('nav-open') ? 'true' : 'false');
    });
  }

  header.querySelectorAll('.nav-item').forEach(function (item) {
    var link = item.querySelector(':scope > a');
    if (!link) return;

    link.addEventListener('click', function (e) {
      if (item.querySelector('.nav-drop')) {
        e.preventDefault();
        var wasOpen = item.classList.contains('open');
        header.querySelectorAll('.nav-item.open').forEach(function (o) { o.classList.remove('open'); });
        if (!wasOpen) item.classList.add('open');
      }
    });

    item.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') item.classList.remove('open');
    });
  });

  document.addEventListener('click', function (e) {
    if (!header.contains(e.target)) {
      header.querySelectorAll('.nav-item.open').forEach(function (o) { o.classList.remove('open'); });
    }
  });
})();

(function () {
  'use strict';
  var form = document.getElementById('contact-form');
  if (!form) return;

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    submitContactForm(form);
  });

  var copyEmail = document.getElementById('copy-email');
  if (copyEmail) {
    copyEmail.addEventListener('click', function () {
      var email = copyEmail.getAttribute('data-copy-email') || 'bd@summed-medtech.com';
      var status = document.getElementById('copy-status');
      copyText(email,
        function () { setCopyStatus(status, copyEmail.getAttribute('data-copied-label') || 'Copied'); },
        function () { setCopyStatus(status, copyEmail.getAttribute('data-copy-error') || 'Could not copy'); });
    });
  }

  var copyInquiry = document.getElementById('cf-copy');
  if (copyInquiry) {
    copyInquiry.addEventListener('click', function () {
      var data = collectContactForm();
      var status = document.getElementById('cf-copy-status');
      if (!data) {
        setCopyStatus(status, copyInquiry.getAttribute('data-copy-error') || 'Could not copy');
        return;
      }
      copyText(composeContactMessage(data),
        function () { setCopyStatus(status, copyInquiry.getAttribute('data-copied-label') || 'Copied'); },
        function () { setCopyStatus(status, copyInquiry.getAttribute('data-copy-error') || 'Could not copy'); });
    });
  }
})();
