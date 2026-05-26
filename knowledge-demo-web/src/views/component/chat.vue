<template>

  <div class="header">
    <div style="font-size: 20px;font-weight: 600">
      智能问答
    </div>
  </div>
  <div class="content">
    <scrollToBottom :messageIndex="messageIndex" height="calc(100vh - 240px)">
      <div style="padding: 0 10px;background: #f1f2f6;">
        <messageItem v-for="message in messages" :message="message" :deleteMsg="deleteMsg" :retry="retryChat"/>
      </div>
    </scrollToBottom>
    <div class="send-card">
      <div class="input-card">
        <lay-textarea
            ref="inputContainer"
            v-model="input"
            placeholder="请输入您的问题"
            style="width:100%"
        >
        </lay-textarea>
        <img src="/icon/send.svg" class="send-btn" @click="send"/>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">

import {onMounted, reactive, ref} from "vue";
import messageItem from './messageItem.vue'
import scrollToBottom from './scrollToBottom.vue'
import Http from "@/api/http";

const messages = reactive([])
const messageIndex = ref(1)
const inputContainer = ref(null)
const input = ref('')
const loading = ref(false)

function send() {
  if (input.value.trim().length === 0) {
    return
  }
  messageIndex.value = messageIndex.value + 1;
  messages.push({
    role: "user",
    content: input.value
  })
  loading.value = true
  Http.post("/chat_message", {
    "input": input.value
  })
      .then((res) => {
        input.value = ''
        messages.push(res.data)
      })
      .finally(() => (loading.value = false));

}

onMounted(() => {
  inputContainer.value.focus()
});
</script>

<style>
.header {
  display: flex;
  justify-content: space-between;
  border-radius: 20px 20px 0 0;
  padding: 20px;
  background: #f1f2f6;
  border-bottom: 1px solid #f1f2f6;
}

.content {
  display: flex;
  justify-content: space-between;
  flex-direction: column;
  height: calc(100vh - 86px);
  background: #f1f2f6;
  border-radius: 0 0 20px 20px;
}

.send-card {
  background: #ffffff;
  margin: 0 20px 20px 20px;
  border-radius: 20px;
}

.tool-bar {
  display: flex;
  padding: 10px;
}

.tool-btn {
  padding: 5px 20px;
  background: #eaf8fa;
  border: none;
  border-radius: 20px;
  cursor: pointer;
  transition: background 0.3s ease;
  display: flex;
  align-items: center;
  justify-content: center;
}

.tool-btn:hover {
  color: #007bff;
  background: #c3f5fb;
}

.input-card {
  height: auto;
  display: flex;
  align-items: flex-end;
  padding: 10px;
}

.layui-textarea {
  border: none;
  resize: none;
  padding: 5px;
  overflow: auto; /* 允许滚动 */
  scrollbar-width: none; /* 隐藏滚动条（Firefox） */
  -ms-overflow-style: none; /* 隐藏滚动条（IE 和 Edge） */
}

.layui-textarea::-webkit-scrollbar {
  display: none; /* 隐藏滚动条（WebKit 浏览器） */
}

.setting-btn {
  width: 20px;
  cursor: pointer;
  transition: transform 0.3s ease;
}

.setting-btn:hover {
  transform: scale(1.2);
}

.send-btn {
  width: 40px;
  cursor: pointer;
  transition: transform 0.3s ease;
}

.send-btn:hover {
  transform: scale(1.1);
}

</style>