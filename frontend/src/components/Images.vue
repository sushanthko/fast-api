<script setup>
import axios from 'axios';
import {onUpdated, ref, watch} from 'vue';
import store from '@/store/index.js';
import {defaultListItemClick, listItemSelector} from '@/util/index.js';

const status = ref('')
const images = ref([])

const getResults = () => {
  axios.get(`/results/${store.directory}`)
    .then(res => {
      const data = res.data;

      status.value = data.status;

      images.value = []
      data.images.forEach(image => images.value.push(image));
    })
    .catch(error => console.error(error));
}

const props = defineProps({
  triggered: {type: String},
  updated: {type: String}
});

const isUpdate = ref(true);

const process = () => {
  axios.get(`/process/${store.directory}`)
    .then(res => {
      status.value = res.data.status;

      emit('reset-status');

      isUpdate.value = false;
    })
    .catch(error => console.error(error));
}

watch(
  () => props.triggered,
  () => {
    if (props.triggered !== '') {
      getResults();

      isUpdate.value = true;
    }
  }
);

watch(
  () => props.updated,
  () => {
    if (props.updated !== '') {
      isUpdate.value = false;

      // Todo: test issues
      getResults();
    }
  }
);

const emit = defineEmits(['image-clicked', 'reset-status']);

const root = ref(null);

watch(root, () => {
  if (root.value == null) {
    store.image = -1;

    emit('image-clicked', -1);
  }
});

const defaultImageClick = () => defaultListItemClick(root.value, isUpdate.value);

const clickImage = (image, element) => {
  store.image = image.source.id;

  emit('image-clicked', image.source.id);

  listItemSelector(element);
}

onUpdated(defaultImageClick);
</script>

<template>
  <div class="card" v-if="status" style="height: auto; max-height: 100%">
    <div class="card-header">Image Files</div>

    <div class="card-body">
      <div v-if="status === 'To label'">
        <h5 class="card-title">Status: <span>{{ status }}</span></h5>

        <p class="card-text">Click on an image file link to label the layers</p>
      </div>

      <div v-else-if="status === 'Labelled'">
        <h5 class="card-title">Status: <span>{{ status }}</span></h5>

        <p class="card-text">Click on <b>Process</b> to complete processing</p>
      </div>

      <div v-else>
        <h5 class="card-title">Status: <span>{{ status }}</span></h5>
      </div>
    </div>

    <ul class="list-group list-group-flush" style="overflow-y: auto" ref="root" v-if="images && images.length >0">
      <li class="list-group-item" v-for="(image, index) in images" :key="index">
        <span>
          <a class="card-link" href="" @click.prevent="clickImage(image, $event.target)">{{ image.source.file }}</a>
        </span>

        <span class="badge rounded-pill text-bg-info mx-2 text-uppercase" v-if="image.labelled">Labelled</span>
      </li>
    </ul>

    <div class="card-body" v-if="status === 'Labelled'">
      <div class="float-start">
        <button type="button" class="btn btn-primary" @click="process">Process</button>
      </div>
    </div>

    <div class="card-body" v-else v-if="images && images.length >0"></div>
  </div>
</template>