<template>

  <lay-container fluid="true" style="padding-top: 14px">
    <lay-card>
      <lay-form style="margin-top: 10px">
        <lay-row>
          <lay-col :md="5">
            <lay-form-item label="节点名称" label-width="80">
              <lay-input
                  v-model="searchQuery.name"
                  placeholder="请输入节点名称"
                  size="sm"
                  :allow-clear="true"
                  style="width: 98%"
              />
            </lay-form-item>
          </lay-col>
          <lay-col :md="5">
            <lay-form-item label="关系类别" label-width="80">
              <lay-input
                  v-model="searchQuery.type"
                  placeholder="请输入关系类别"
                  size="sm"
                  :allow-clear="true"
                  style="width: 98%"
              />
            </lay-form-item>
          </lay-col>
          <lay-col :md="4">
            <lay-form-item label-width="20">
              <lay-button
                  style="margin-left: 20px"
                  type="primary"
                  size="sm"
                  @click="getGraph"
              >
                查询
              </lay-button>
              <lay-button
                  style="margin-left: 10px"
                  size="sm"
                  @click="toReset"
              >
                重置
              </lay-button>
            </lay-form-item>
          </lay-col>
        </lay-row>
      </lay-form>
    </lay-card>
    <NeoV :data="datasource" :styles="neoStyles"/>
  </lay-container>
</template>
<script setup lang="ts">
import {onMounted, ref} from 'vue'
import NeoV from './../../component/NeoV.vue'
import Http from "@/api/http";

const loading = ref(false)
const neoStyles = ref({})
neoStyles.value = {
  width: "100%",
  height: "calc(100vh - 130px)"
}
let datasource = ref<any>([])
const searchQuery = ref({
  name: '',
  type: ''
})

function toReset() {
  searchQuery.value = {
    name: '',
    type: ''
  }
}

async function getGraph() {
  loading.value = true
  Http.post("/search_name_kg", searchQuery.value)
      .then((res) => {
        datasource.value = res.data
      })
      .finally(() => (loading.value = false));
}

onMounted(() => {
  getGraph()
})
</script>

<style scoped>

.search-input {
  display: inline-block;
  width: 98%;
  margin-right: 10px;
}

</style>