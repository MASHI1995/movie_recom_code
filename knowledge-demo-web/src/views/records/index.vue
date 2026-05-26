<template>
  <div style="padding: 40px 120px;background: #ffffff;min-height: 100vh">
    <div style="width: 100%;display: flex;justify-content: center;font-size: 40px;font-weight: 700;margin-bottom: 40px">
      历史记录
    </div>
    
    <lay-tab type="brief" v-model="activeTab">
      <lay-tab-item title="问答记录" id="chat">
        <lay-table
            :columns="chatColumns"
            :dataSource="chatData"
            :page="chatPage"
            @change="changeChatPage"
        >
          <template v-slot:question="{row}">
            <div style="max-width: 300px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">
              {{ row.question }}
            </div>
          </template>
          <template v-slot:answer="{row}">
            <div style="max-width: 400px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">
              {{ row.answer }}
            </div>
          </template>
        </lay-table>
      </lay-tab-item>
      
      <lay-tab-item title="推荐记录" id="recommend">
        <lay-table
            :columns="recommendColumns"
            :dataSource="recommendData"
            :page="recommendPage"
            @change="changeRecommendPage"
        >
          <template v-slot:movie_name="{row}">
            <span style="font-weight: bold; color: #1890ff;">{{ row.movie_name }}</span>
          </template>
          <template v-slot:recommend_movies="{row}">
            <div style="display: flex; flex-wrap: wrap; gap: 5px;">
              <lay-tag v-for="(movie, index) in parseMovies(row.recommend_movies)" :key="index" type="primary" size="sm">
                {{ movie.name }}
              </lay-tag>
            </div>
          </template>
        </lay-table>
      </lay-tab-item>
    </lay-tab>
  </div>
</template>

<script setup>
import {onMounted, ref} from "vue";
import Http from "@/api/http";

const activeTab = ref('chat')

const chatColumns = ref([
  {
    title: '序号',
    key: 'id',
    width: '80px'
  },
  {
    title: '问题',
    customSlot: 'question',
    width: '300px'
  },
  {
    title: '回答',
    customSlot: 'answer',
    width: '400px'
  },
  {
    title: '时间',
    key: 'create_time',
    width: '180px'
  }
])

const recommendColumns = ref([
  {
    title: '序号',
    key: 'id',
    width: '80px'
  },
  {
    title: '查询电影',
    customSlot: 'movie_name',
    width: '200px'
  },
  {
    title: '推荐结果',
    customSlot: 'recommend_movies',
    width: '500px'
  },
  {
    title: '时间',
    key: 'create_time',
    width: '180px'
  }
])

const chatData = ref([])
const recommendData = ref([])

const chatPage = ref({
  current: 1,
  limit: 10,
  total: 0,
  layout: ['prev', 'page', 'next', 'limits', 'count']
})

const recommendPage = ref({
  current: 1,
  limit: 10,
  total: 0,
  layout: ['prev', 'page', 'next', 'limits', 'count']
})

function loadChatRecords() {
  Http.get(`/api/chat_records?page=${chatPage.value.current}&limit=${chatPage.value.limit}`).then((res) => {
    chatData.value = res.data.list
    chatPage.value.total = res.data.total
  })
}

function loadRecommendRecords() {
  Http.get(`/api/recommend_records?page=${recommendPage.value.current}&limit=${recommendPage.value.limit}`).then((res) => {
    recommendData.value = res.data.list
    recommendPage.value.total = res.data.total
  })
}

function changeChatPage(current, limit) {
  chatPage.value.current = current
  chatPage.value.limit = limit
  loadChatRecords()
}

function changeRecommendPage(current, limit) {
  recommendPage.value.current = current
  recommendPage.value.limit = limit
  loadRecommendRecords()
}

function parseMovies(moviesStr) {
  try {
    return JSON.parse(moviesStr) || []
  } catch {
    return []
  }
}

onMounted(() => {
  loadChatRecords()
  loadRecommendRecords()
})
</script>

<style scoped>
</style>
