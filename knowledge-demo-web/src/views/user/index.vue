<template>
  <!-- 个人信息区域 -->
  <div style="width: 100%;padding: 120px;display: flex; padding-bottom: 50px;">
    <img src="/user.png" style="width: 300px;margin-right: 120px;border-radius: 20px"/>
    <div>
      <div style="font-size: 40px;font-weight: 700; display:flex; align-items:center; gap:10px; flex-wrap: wrap;">
        {{ datasource.name }}
        <lay-tag :type="datasource.role === 'admin' ? 'danger' : 'primary'" size="lg">
          {{ datasource.role === 'admin' ? '管理员' : '普通用户' }}
        </lay-tag>
        <lay-button
            prefix-icon="layui-icon-edit"
            size="xs"
            type="normal"
            radius style="margin-left: 10px"
            @click="edit"
        >
          修改
        </lay-button>
        <lay-button
            prefix-icon="layui-icon-password"
            size="xs"
            type="primary"
            radius
            @click="openPasswordLayer"
        >
          修改密码
        </lay-button>
      </div>
      <div style="margin-top: 20px;color: #7c7c7c">
        {{ datasource.desc }}
      </div>
      <div style="margin-top: 20px">
        年龄：{{ datasource.age }}
      </div>
      <div style="margin-top: 20px">
        手机号：{{ datasource.phone_num }}
      </div>
      <div style="margin-top: 20px">
        邮箱：{{ datasource.email }}
      </div>
      <div style="margin-top: 20px">
        学校：{{ datasource.school }}
      </div>
      <div style="margin-top: 20px">
        专业：{{ datasource.major }}
      </div>
    </div>
  </div>

  <!-- 新增：用户管理列表区域 -->
  <!-- 只有当 userList 有数据时才显示 -->
  <div v-if="userList.length > 0" style="padding: 0 120px 120px 120px;">
    <lay-line content-position="left" theme="green">管理员用户管理</lay-line>

    <lay-table
      :columns="columns"
      :data-source="userList"
      even
      style="margin-top: 20px"
    >
      <template #role="{ row }">
        <lay-tag :type="row.role === 'admin' ? 'danger' : 'primary'">
          {{ row.role === 'admin' ? '管理员' : '普通用户' }}
        </lay-tag>
      </template>

      <!-- 自定义操作列 -->
      <template #operator="{ row }">
        <lay-button
          type="danger"
          size="xs"
          prefix-icon="layui-icon-delete"
          :disabled="row.role === 'admin' || row.id === 1"
          @click="removeUser(row)"
        >
          删除
        </lay-button>
      </template>
    </lay-table>
  </div>

  <!-- 修改信息的弹窗 -->
  <lay-layer
      v-model="visible"
      title="修改个人信息"
      shade="true"
  >
    <lay-form ref="formRef" :model="formData" style="width: 600px;padding:20px">
      <lay-form-item label="姓名" prop="name" :required="true">
        <lay-input v-model="formData['name']"></lay-input>
      </lay-form-item>
      <lay-form-item label="个性签名" prop="desc" :required="true">
        <lay-textarea
            ref="inputContainer"
            v-model="formData.desc"
            placeholder="请输入您的个性签名"
            style="width:100%"
        />
      </lay-form-item>
      <lay-form-item label="年龄" prop="age" :required="true">
        <lay-input v-model="formData['age']"></lay-input>
      </lay-form-item>
      <lay-form-item label="手机号" prop="phone_num">
        <lay-input v-model="formData['phone_num']"></lay-input>
      </lay-form-item>
      <lay-form-item label="邮箱" prop="email">
        <lay-input v-model="formData['email']"></lay-input>
      </lay-form-item>
      <lay-form-item label="学校" prop="school">
        <lay-input v-model="formData['school']"></lay-input>
      </lay-form-item>
      <lay-form-item label="专业" prop="major">
        <lay-input v-model="formData['major']"></lay-input>
      </lay-form-item>
      <lay-form-item style="text-align: right">
        <lay-button type="normal" style="width: 100px" @click="editSubmit" prefix-icon="layui-icon-ok">提交</lay-button>
        <lay-button style="width: 100px" @click="close" prefix-icon="layui-icon-close">取消</lay-button>
      </lay-form-item>
    </lay-form>
  </lay-layer>

  <lay-layer v-model="passwordVisible" title="修改密码" shade>
    <lay-form :model="passwordForm" style="width: 520px;padding:20px">
      <lay-form-item label="原密码" :required="true">
        <lay-input v-model="passwordForm.old_password" password type="password"></lay-input>
      </lay-form-item>
      <lay-form-item label="新密码" :required="true">
        <lay-input v-model="passwordForm.new_password" password type="password"></lay-input>
      </lay-form-item>
      <lay-form-item label="确认新密码" :required="true">
        <lay-input v-model="passwordForm.confirm_password" password type="password"></lay-input>
      </lay-form-item>
      <lay-form-item style="text-align: right">
        <lay-button type="primary" style="width: 120px" @click="submitPassword">提交</lay-button>
        <lay-button style="width: 120px" @click="passwordVisible = false">取消</lay-button>
      </lay-form-item>
    </lay-form>
  </lay-layer>
</template>

<script setup>
import {onMounted, ref} from "vue";
import Http from "@/api/http";
import {layer} from "@layui/layui-vue";

// 个人信息数据
const datasource = ref({})
// 弹窗显示控制
const visible = ref(false)
// 表单数据
const formData = ref({})
// 所有用户列表数据
const userList = ref([])
const passwordVisible = ref(false)
const passwordForm = ref({
  old_password: '',
  new_password: '',
  confirm_password: ''
})

// 表格列定义
const columns = [
  { title: 'ID', key: 'id', width: '80px', align: 'center' },
  { title: '姓名', key: 'name', width: '120px' },
  { title: '角色', key: 'role', width: '120px', align: 'center', customSlot: 'role' },
  { title: '账号', key: 'account', width: '180px' },
  { title: '邮箱', key: 'email', minWidth: '220px' },
  { title: '操作', key: 'operator', width: '100px', align: 'center', customSlot: 'operator' }
]

// 1. 查询个人信息
function query() {
  Http.get("/api/userinfo")
      .then((res) => {
        datasource.value = res.data || {}
      })
}

// 2. 查询所有用户列表
function queryAllUsers() {
  Http.get("/api/all_users")
      .then((res) => {
        let list = res.data || res;
        if (res.code === 200 && res.data) list = res.data;

        userList.value = Array.isArray(list) ? list : [];
        console.log("获取到的用户列表:", userList.value);
      })
}

// 打开编辑弹窗
function edit() {
  visible.value = true
  const source = datasource.value || {}
  formData.value = {
    id: source.id,
    name: source.name || '',
    desc: source.desc || '',
    age: source.age || '',
    phone_num: source.phone_num || '',
    email: source.email || '',
    school: source.school || '',
    major: source.major || ''
  }
}

// 提交个人信息修改
function editSubmit() {
  Http.put("/api/update_user", formData.value)
      .then((res) => {
        if (res.code === 200) {
          layer.msg(res.msg || "保存成功", {icon: 1})
          query()
          queryAllUsers()
          visible.value = false
        } else {
          layer.msg(res.msg || "保存失败", {icon: 2})
        }
      })
}

function close() {
  visible.value = false
}

function openPasswordLayer() {
  passwordForm.value = {
    old_password: '',
    new_password: '',
    confirm_password: ''
  }
  passwordVisible.value = true
}

function submitPassword() {
  Http.post('/api/change_password', passwordForm.value)
    .then((res) => {
      if (res.code === 200) {
        layer.msg(res.msg || '密码修改成功', {icon: 1})
        passwordVisible.value = false
      } else {
        layer.msg(res.msg || '密码修改失败', {icon: 2})
      }
    })
}

function removeUser(row) {
  if (!row.id) {
    layer.msg("该行数据没有ID，无法删除", { icon: 2 });
    return;
  }

  Http.post("/api/delete_user", { id: row.id })
      .then((res) => {
        if (res.code === 200) {
          layer.msg("删除成功", { icon: 1, time: 1000 });
          queryAllUsers();
        } else {
          layer.msg(res.msg || "删除失败", { icon: 2 });
        }
      })
      .catch((err) => {
        console.error("请求报错:", err);
        layer.msg("网络请求错误", { icon: 2 });
      });
}

// 页面加载完成后执行
onMounted(() => {
  query()
  queryAllUsers()
})
</script>
