<template>
  <div>
    <div
        v-if="message.role === 'assistant'"
        style="width: 100%;display:flex;flex-direction: column;align-items: flex-start;padding: 5px 10px"
    >
      <div class="message-ai">
        <div style="width: 100%;display: flex;align-items: flex-start">
          <img src="/icon/bot.svg" style="width: 30px;margin-right: 5px"/>
          <div class="message">
            <div
                ref="messageContent"
                v-if="message.content"
                v-html="md.render(message.content)"
            ></div>
          </div>
        </div>
      </div>
    </div>
    <div v-else style="padding: 5px 10px">
      <div class="message-user">
        <div
            v-if="message.content"
            v-html="md.render(message.content)"
            style="max-width:98%;background: #e0dfff;"
            class="message"
        >
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import markdownIt from 'markdown-it';
import hljs from 'highlight.js';
import 'highlight.js/styles/atom-one-dark-reasonable.css';
import {onMounted, ref, watch} from "vue";
import copy from 'copy-to-clipboard';
import {layer} from "@layui/layui-vue";

const props = defineProps({
  message: {
    type: Object,
    default() {
      return {};
    },
  },
  deleteMsg: {
    type: Function,
    required: true
  },
  retry: {
    type: Function,
    required: true
  }
});

const message = ref({})
const messageContent = ref(null)

const md = new markdownIt({
  highlight: function (str, lang) {
    const copyEl = `<span class='copy-code-button' style="padding:2px 5px;font-size: 12px">复制</span>`;
    if (lang && hljs.getLanguage(lang)) {
      try {
        return `<pre class='hljs' style='padding: 10px; border-radius: 5px; margin: 5px 0'>${copyEl}<span class="code-item" style="display: none">${str}</span><code class='code'>${
            hljs.highlight(lang, str, true).value
        }</code></pre>`;
      } catch (__) {
      }
    }
    return `<pre class='hljs'>${copyEl}<code>${md.utils.escapeHtml(str)}</code></pre>`;
  },
});

const copyToClipboard = async (text) => {
  try {
    await navigator.clipboard.writeText(text);
    return Promise.resolve('已复制');
  } catch (error) {
    const textArea = document.createElement('textarea');
    textArea.value = text;
    document.body.appendChild(textArea);
    textArea.focus();
    textArea.select();
    try {
      document.execCommand('复制');
    } catch (error) {
      return Promise.reject('Error');
    }
    document.body.removeChild(textArea);
    return Promise.resolve('已复制');
  }
};

const copyMsg = (message) => {
  copy(message.content);
  layer.msg("已复制", {icon: 1})
}

onMounted(() => {
  document.body.addEventListener('click', (event) => {
    if (event.target.className === 'copy-code-button') {
      const code = event.target.nextElementSibling.innerHTML;
      if (code) {
        copyToClipboard(code)
            .then(() => {
              event.target.innerHTML = '已复制';
            })
            .finally(() => {
              setTimeout(() => {
                event.target.innerHTML = '复制';
              }, 1000);
            });
      }
    }
  });
  message.value = props.message
  watch(
      () => props.message,
      () => {
        message.value = props.message
      }
  );
});

</script>

<style scoped>
.message-ai {
  width: 100%;
  display: flex;
  flex-direction: column;
  justify-content: left;
}

.message-user {
  width: 100%;
  display: flex;
  justify-content: right;
}

.message {
  border-radius: 5px;
  margin-bottom: 10px;
  overflow: hidden;
  transition: max-height 0.3s ease-out;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  padding: 5px 10px;
  background: #ffffff;
}

.shadow-overlay {
  position: absolute;
  bottom: 50px;
  left: 0;
  right: 0;
  height: 40px; /* 阴影遮罩的高度 */
  background: linear-gradient(to bottom, rgba(255, 255, 255, 10%), rgba(255, 255, 255, 1));
}

.expand-button {
  position: absolute;
  bottom: 10px; /* 按钮距离底部的距离 */
  left: 50%; /* 水平居中 */
  transform: translateX(-50%); /* 水平居中 */
  padding: 5px 10px;
  background-color: #007bff;
  color: white;
  border: none;
  border-radius: 5px;
  cursor: pointer;
}

.message-collapsed {
  max-height: 200px;
}

/* 图片自适应样式 */
.message img {
  max-width: 100%;
  height: auto;
  display: block;
  margin: 5px 0;
  border-radius: 4px;
}

/* 确保图片容器不会溢出 */
.message {
  word-wrap: break-word;
  overflow-wrap: break-word;
}

</style>