<template>
  <div style="display: flex;">
    <div :style="styles">
      <RelationGraph ref="graphRef" :options="graphOptions" @node-click="onNodeClick">
        <template #node="{node}">
          <div style="display:flex;justify-content:center;">
            <div class="node-text" style="width:160px">
              {{ node.text }}
            </div>
          </div>
        </template>
      </RelationGraph>
    </div>

    <lay-layer :title="false" :closeBtn="false" type="drawer" area="600px" v-model="visible">
      <div class="global-setup" style="padding: 24px">
        <div style="display: flex;align-items: center">
          <div style="font-size: 16px;font-weight: bold" :style="'color:' + selectNode.color">
            {{ selectNode.name }}
          </div>
          <lay-tag style="margin-left: 20px">
            &nbsp;{{ selectNode.type }}
          </lay-tag>
        </div>

        <lay-line style="margin: 20px 0"></lay-line>

        <div
          v-for="(value, key) in selectNode"
          :key="key"
        >
          <div
            style="display: flex;margin-top: 10px"
            v-if="!['id', 'name', 'type', 'color', 'images', 'image', 'local_image'].includes(key)"
          >
            <div style="width: 100px">
              <lay-tag>{{ key }}：</lay-tag>
            </div>
            <div style="margin-left: 20px;word-break: break-all;">
              {{ value }}
            </div>
          </div>
        </div>

        <div v-if="previewImage" style="margin-top: 20px">
          <img
            :src="previewImage"
            alt="电影封面"
            style="width: 100%; max-height: 500px; object-fit: contain; border-radius: 6px;"
          />
        </div>
      </div>
    </lay-layer>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref, watch } from "vue";
import RelationGraph, { RelationGraphComponent, RGOptions } from 'relation-graph-vue3';
import { layer } from "@layui/layui-vue";

const visible = ref(false);

const props = defineProps({
  data: {
    type: Object,
    default() {
      return {};
    },
  },
  styles: {
    type: Object,
    default() {
      return {};
    },
  },
});

// 定义不同层级/类型的节点样式配置
const nodeProperties = [
  { width: 50, height: 50, color: '#8dcc93' },
  { width: 50, height: 50, color: '#57c7e3' },
  { width: 50, height: 50, color: '#ec719d' },
  { width: 50, height: 50, color: '#f16667' },
  { width: 50, height: 50, color: '#4c8eda' },
  { width: 50, height: 50, color: '#f79767' },
  { width: 50, height: 50, color: '#d9c8ae' }
];

const graphOptions: RGOptions = {
  debug: false,
  defaultNodeBorderWidth: 0,
  defaultNodeColor: 'rgba(238, 178, 94, 1)',
  allowSwitchLineShape: true,
  allowSwitchJunctionPoint: true,
  defaultLineShape: 1,
  isMoveByParentNode: false,
  layouts: [
    {
      label: 'Auto Layout',
      layoutName: 'force',
      layoutClassName: 'seeks-layout-force'
    }
  ],
  defaultJunctionPoint: 'border',
  allowShowMiniToolBar: false
};

const graphRef = ref<RelationGraphComponent>();

let datasource = reactive<{
  nodes: any[],
  lines: any[],
}>({
  nodes: [],
  lines: [],
});

const selectNode = ref<any>({});
selectNode.value = {};

const previewImage = computed(() => {
  if (selectNode.value?.local_image) {
    return selectNode.value.local_image;
  }

  if (selectNode.value?.type === 'CoverLocal' && selectNode.value?.name) {
    const filename = String(selectNode.value.name).replace(/\\/g, '/').split('/').pop();
    return filename ? `/static/movie_covers/${filename}` : '';
  }

  if (selectNode.value?.image) {
    return selectNode.value.image;
  }

  return '';
});

const onNodeClick = (nodeObject) => {
  selectNode.value = {
    id: nodeObject.id,
    color: nodeObject.color,
    ...nodeObject.data
  };
  console.log(selectNode.value);
  visible.value = true;
};

const setGraphData = async (data) => {
  datasource.nodes = [];
  datasource.lines = [];

  if (!data.nodes || data.nodes.length === 0) {
    const graphInstance = graphRef.value!.getInstance();
    await graphInstance.setJsonData({ nodes: [], lines: [] }).then(() => {
      graphInstance.moveToCenter();
      graphInstance.zoomToFit();
    });
    layer.msg('未查询到数据');
    return;
  }

  const uniqueTypes = [...new Set(data.nodes.map(item => item.type))];

  const colorMapping = {};
  uniqueTypes.forEach((type: any, index) => {
    colorMapping[type] = nodeProperties[index % nodeProperties.length];
  });

  data.nodes.forEach(item => {
    const node = {
      id: item.id,
      text: item.name,
      ...colorMapping[item.type],
      data: { ...item }
    };
    datasource.nodes.push(node);
  });

  data.lines.forEach(line => {
    if (!datasource.lines.some(item => String(item.from) === String(line.from) && String(item.to) === String(line.to))) {
      line.from = String(line.from);
      line.to = String(line.to);
      datasource.lines.push(line);
    }
  });

  const graphInstance = graphRef.value!.getInstance();
  await graphInstance.setJsonData(datasource).then(() => {
    graphInstance.moveToCenter();
    graphInstance.zoomToFit();
  });
};

onMounted(() => {
  watch(
    () => props.data,
    () => {
      setGraphData(props.data);
    }
  );

  if (props.data && props.data.nodes) {
    setGraphData(props.data);
  }
});
</script>

<style scoped>
.node-text {
  color: #008489;
  position: absolute;
  top: 100%;
  text-align: center;
  pointer-events: none;
}
</style>