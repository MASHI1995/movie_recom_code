import {Result} from "../types/result";
import {User} from "../types/user";

let user: User = {
    'userId': '1992',
    'username': 'admin',
}

const menus = [
    {
        id: '/knowledge/graph',
        icon: "layui-icon-set",
        title: '知识图谱',
    },
    {
        id: '/movie',
        icon: "layui-icon-service",
        title: '电影推荐',
    },
    {
        id: '/chat',
        icon: "layui-icon-service",
        title: '知识问答',
    },
    {
        id: '/records',
        icon: "layui-icon-list",
        title: '历史记录',
    },
    {
        id: '/user',
        icon: "layui-icon-service",
        title: '个人中心',
    }

]
const graph = {}

const getInfo = (req: any, res: any) => {
    let item = JSON.parse(req.body);
    let token = item ? item.token : null;
    let result: Result = {
        code: 200,
        msg: "操作成功",
        data: user,
        success: true
    }
    if (item || token) {
        result.code = 99998;
        result.msg = "请重新登录";
        result.success = false;
    }
    return result;
}

const getPermission = (req: any, res: any) => {
    let item = JSON.parse(req.body);
    let token = item ? item.token : null;
    let result: Result = {
        code: 200,
        msg: "操作成功",
        data: ['sys:user:add', 'sys:user:edit', 'sys:user:delete', 'sys:user:import', 'sys:user:export'],
        success: true
    }
    if (item || token) {
        result.code = 99998;
        result.msg = "请重新登录";
        result.success = false;
    }
    return result;
}

const getMenu = (req: any, res: any) => {
    let item = JSON.parse(req.body);
    let token = item ? item.token : null;
    let result: Result = {
        code: 200,
        msg: "操作成功",
        data: menus,
        success: true
    }
    if (item || token) {
        result.code = 99998;
        result.msg = "请重新登录";
        result.success = false;
    }
    return result;
}

const getLogin = (req: any, res: any) => {
    let item = JSON.parse(req.body);
    let account = item.account;
    let password = item.password;
    if (account === 'admin' && password === '123456') {
        return {
            'code': 200,
            'msg': '登陆成功',
            'data': {
                'userId': '35002',
                'token': 'eyJhbGciOiJIUzUxMiJ9.eyJ1c2VySWQiOiJhZG1pbiIsInVzZXJOYW1lIjoiYWRtaW4iLCJvcmdDb2RlIjoiMzUwMDAiLCJkZXB0Q29kZSI6IjM1MDAwIiwiYXVkIjoiYWRtaW4iLCJpc3MiOiJhZG1pbiIsImV4cCI6MTU5MzUzNTU5OH0.0pJAojRtT5lx6PS2gH_Q9BmBxeNlgBL37ABX22HyDlebbr66cCjVYZ0v0zbLO_9241FX9-FZpCkEqE98MQOyWw',
            }
        }
    } else {
        return {
            'code': 500,
            'msg': '登陆失败,账号密码不正确'
        }
    }
}

export default {
    getInfo,
    getPermission,
    getMenu,
    getLogin
}
