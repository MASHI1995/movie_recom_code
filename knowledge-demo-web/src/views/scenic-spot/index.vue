<template>
  <div style="padding: 40px 120px;background: #ffffff;min-height: 100vh">
    <div style="width: 100%;display: flex;justify-content: center;font-size: 40px;font-weight: 700;margin-bottom: 40px">
      电影查询与推荐
      <img src="/icon/recommend.svg" style="width: 40px;margin-left: 20px"/>
    </div>
    <div style="margin-bottom: 20px">
      <lay-input v-model="searchName" style="width: 600px" placeholder="搜索电影"/>
      <lay-button @click="query" type="normal" style="width: 100px;margin-left: 20px;">查询
      </lay-button>
    </div>
    <lay-table
        :columns="columns"
        :dataSource="dataSource"
        :page="page"
        @change="changePage"
    >
      <template v-slot:image="{row}">
        <img :src="row.local_image || row.image"
             style="width: 80px; height: 120px; object-fit: cover; border-radius: 4px;"
             @error="handleImageError"
             :data-id="row.id"/>
      </template>
      <template v-slot:rating="{row}">
        <span style="color: #ff6b6b; font-weight: bold;">{{ row.rating || '暂无评分' }}</span>
      </template>
      <template v-slot:regions="{row}">
        <span>{{ row.regions && row.regions.length > 0 ? row.regions.join(' / ') : '未知' }}</span>
      </template>
      <template v-slot:types="{row}">
        <div style="display: flex; flex-wrap: wrap; gap: 5px;">
          <lay-tag v-for="type in row.types" :key="type" type="primary" size="sm">{{ type }}</lay-tag>
        </div>
      </template>
      <template v-slot:release_date="{row}">
        <span>{{ row.release_date || '未知' }}</span>
      </template>
      <template v-slot:operator="{row}">
        <div style="display:flex; gap: 8px; flex-wrap: wrap;">
          <lay-button size="xs" type="normal" @click="recommend(row)">推荐</lay-button>
          <lay-button size="xs" @click="openCommentLayer(row)">评论</lay-button>
        </div>
      </template>
    </lay-table>

    <lay-layer
        v-model="visible"
        title="推荐电影列表"
        shade="true"
        :area="['900px', '600px']"
    >
      <div style="padding: 20px">
        <div v-if="recommendList.length === 0" style="text-align: center; color: #999; padding: 40px;">
          暂无推荐结果
        </div>
        <div v-else>
          <div v-for="(recommend, index) in recommendList" :key="index"
               style="margin-bottom: 20px; padding: 15px; border: 1px solid #e8e8e8; border-radius: 8px; display: flex; align-items: center;">
            <div style="width: 60px; height: 60px; background: #f0f0f0; border-radius: 50%; display: flex; align-items: center; justify-content: center; margin-right: 15px; font-size: 24px; font-weight: bold; color: #1890ff;">
              {{ index + 1 }}
            </div>
            <div style="width: 80px; margin-right: 15px;">
              <img :src="recommend.local_image || recommend.image"
                   style="width: 80px; height: 120px; object-fit: cover; border-radius: 4px;"
                   @error="handleRecommendImageError"
                   :data-id="recommend.id"/>
            </div>
            <div style="flex: 1;">
              <div style="font-size: 18px; font-weight: bold; margin-bottom: 5px;">{{ recommend.name }}</div>
              <div style="color: #666; font-size: 14px; margin-bottom: 5px;">
                <span v-if="recommend.regions && recommend.regions.length > 0" style="margin-right: 15px;">地区: {{ recommend.regions.join(' / ') }}</span>
              </div>
              <div style="color: #666; font-size: 14px;">
                <span v-if="recommend.types && recommend.types.length > 0">类型:
                  <lay-tag v-for="type in recommend.types" :key="type" type="primary" size="sm" style="margin-right: 5px;">{{ type }}</lay-tag>
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </lay-layer>

    <lay-layer
        v-model="commentVisible"
        :title="commentTitle"
        shade="true"
        :area="['860px', '650px']"
    >
      <div style="padding: 20px; background: #fff; max-height: 580px; overflow-y: auto;">
        <div style="margin-bottom: 20px; padding: 16px; border-radius: 12px; background: #f7f8fa;">
          <div style="font-size: 22px; font-weight: 700; margin-bottom: 6px;">{{ currentMovie.name || '当前电影' }}</div>
          <div style="color: #666; line-height: 1.8;">
            <span style="margin-right: 18px;">评分：{{ currentMovie.rating || '暂无评分' }}</span>
            <span style="margin-right: 18px;">上映：{{ currentMovie.release_date || '未知' }}</span>
            <span>地区：{{ currentMovie.regions && currentMovie.regions.length ? currentMovie.regions.join(' / ') : '未知' }}</span>
          </div>
        </div>

        <div style="margin-bottom: 24px;">
          <div style="font-size: 16px; font-weight: 600; margin-bottom: 12px;">发表评论</div>
          <lay-textarea
              v-model="commentForm.content"
              placeholder="请输入你对这部电影的看法，最多 500 字"
              :rows="4"
          />
          <div style="display:flex; justify-content: space-between; align-items: center; margin-top: 10px;">
            <div style="color: #999; font-size: 13px;">
              当前身份：
              <span style="color:#16baaa; font-weight: 600;">{{ isAdmin ? '管理员' : '普通用户' }}</span>
              <span v-if="isAdmin">，可删除任意用户评论</span>
            </div>
            <lay-button type="primary" :loading="commentSubmitting" @click="submitComment">发布评论</lay-button>
          </div>
        </div>

        <div>
          <div style="display:flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
            <div style="font-size: 16px; font-weight: 600;">评论列表</div>
            <lay-button size="sm" @click="loadComments">刷新</lay-button>
          </div>

          <div v-if="commentList.length === 0"
               style="padding: 36px 0; text-align: center; color: #999; background: #fafafa; border-radius: 10px;">
            暂无评论，来发表第一条评论吧
          </div>

          <div v-else style="display:flex; flex-direction: column; gap: 12px;">
            <div v-for="item in commentList" :key="item.id"
                 style="padding: 16px; border: 1px solid #ececec; border-radius: 12px; background: #fff;">
              <div style="display:flex; justify-content: space-between; align-items: center; margin-bottom: 10px; gap: 12px;">
                <div style="display:flex; align-items: center; gap: 8px; flex-wrap: wrap;">
                  <span style="font-size: 16px; font-weight: 700; color:#333;">{{ item.user_name || '匿名用户' }}</span>
                  <lay-tag size="sm" type="primary" v-if="item.user_id === currentUser.id">我</lay-tag>
                  <lay-tag size="sm" type="danger" v-if="item.user_id === 1 || item.role === 'admin' || item.is_admin">管理员</lay-tag>
                </div>
                <div style="display:flex; align-items:center; gap: 10px;">
                  <span style="color:#999; font-size: 13px;">{{ item.create_time }}</span>
                  <lay-button v-if="isAdmin"
                              type="danger"
                              size="xs"
                              @click="deleteComment(item)">
                    删除
                  </lay-button>
                </div>
              </div>
              <div style="color:#444; line-height: 1.9; white-space: pre-wrap; word-break: break-all;">{{ item.content }}</div>
            </div>
          </div>
        </div>
      </div>
    </lay-layer>
  </div>
</template>

<script setup>
import {computed, onMounted, ref} from "vue";
import Http from "@/api/http";
import {layer} from "@layui/layui-vue";

const columns = ref([
  {
    title: '电影名称',
    key: 'name',
    width: '200px'
  },
  {
    title: '电影海报',
    customSlot: 'image',
    width: '120px'
  },
  {
    title: '评分',
    customSlot: 'rating',
    width: '100px'
  },
  {
    title: '地区',
    customSlot: 'regions',
    width: '150px'
  },
  {
    title: '类型',
    customSlot: 'types',
    width: '200px'
  },
  {
    title: '上映日期',
    customSlot: 'release_date',
    width: '120px'
  },
  {
    title: '操作',
    width: '170px',
    customSlot: 'operator',
    key: 'operator',
    fixed: 'right'
  }
])

const dataSource = ref([])
const recommendList = ref([])
const visible = ref(false)
const searchName = ref('')
const currentUser = ref({})
const commentVisible = ref(false)
const commentList = ref([])
const commentSubmitting = ref(false)
const currentMovie = ref({})
const commentForm = ref({
  movie_name: '',
  content: ''
})

const commentTitle = computed(() => {
  const movieName = currentMovie.value?.name || '电影'
  return `${movieName} · 用户评论`
})

const isAdmin = computed(() => {
  return currentUser.value?.role === 'admin' || currentUser.value?.is_admin || currentUser.value?.id === 1
})

// 分页配置
const page = ref({
  current: 1,
  limit: 10,
  total: 0,
  layout: ['prev', 'page', 'next', 'limits', 'count']
})

function query() {
  Http.post("/api/find_movie_list", {
    search_name: searchName.value
  }).then((res) => {
    dataSource.value = res.data
    page.value.total = res.data.length
  })
}

function recommend(row) {
  Http.post("/api/recommend", {name: row.name}).then((res) => {
    recommendList.value = res.data || []
    visible.value = true
  })
}

function openCommentLayer(row) {
  currentMovie.value = {...row}
  commentForm.value = {
    movie_name: row.name,
    content: ''
  }
  commentVisible.value = true
  loadComments()
}

function loadComments() {
  if (!commentForm.value.movie_name) return
  Http.get(`/api/comments/list?movie_name=${encodeURIComponent(commentForm.value.movie_name)}`).then((res) => {
    commentList.value = res.data || []
  })
}

function submitComment() {
  if (!commentForm.value.movie_name) {
    layer.msg('未选择电影', {icon: 2})
    return
  }
  if (!commentForm.value.content || !commentForm.value.content.trim()) {
    layer.msg('请输入评论内容', {icon: 2})
    return
  }

  commentSubmitting.value = true
  Http.post('/api/comments/add', commentForm.value)
      .then((res) => {
        if (res.code === 200) {
          layer.msg(res.msg || '评论成功', {icon: 1})
          commentForm.value.content = ''
          loadComments()
        } else {
          layer.msg(res.msg || '评论失败', {icon: 2})
        }
      })
      .finally(() => {
        commentSubmitting.value = false
      })
}

function deleteComment(item) {
  Http.post('/api/comments/delete', {id: item.id}).then((res) => {
    if (res.code === 200) {
      layer.msg(res.msg || '删除成功', {icon: 1})
      loadComments()
    } else {
      layer.msg(res.msg || '删除失败', {icon: 2})
    }
  })
}

function loadCurrentUser() {
  Http.get('/api/userinfo').then((res) => {
    currentUser.value = res.data || {}
  })
}

function changePage(current, limit) {
  page.value.current = current
  page.value.limit = limit
}

function handleImageError(e) {
  // 如果本地图片加载失败，使用网络图片
  const img = e.target
  const row = dataSource.value.find(item => item.id === img.dataset.id)
  if (row && row.image && img.src !== row.image) {
    img.src = row.image
  }
}

function handleRecommendImageError(e) {
  // 如果本地图片加载失败，使用网络图片
  const img = e.target
  const row = recommendList.value.find(item => item.id === img.dataset.id)
  if (row && row.image && img.src !== row.image) {
    img.src = row.image
  }
}

onMounted(() => {
  query()
  loadCurrentUser()
})
</script>

<style scoped>
</style>
