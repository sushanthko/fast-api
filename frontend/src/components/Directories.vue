<script setup>
import axios from 'axios';
import store from '@/store/index.js';
import {onMounted, onUpdated, ref} from 'vue';
import {defaultListItemClick, listItemSelector} from '@/util/index.js';

const directories = ref([]);

const getDirectories = () => {
  axios.get('/directories')
    .then(res => {

      directories.value = []

      res.data.forEach(directory => directories.value.push(directory));
    })
    .catch(error => console.error(error));
};

const emit = defineEmits(['directory-clicked']);

const root = ref(null);

const directoryClick = () => defaultListItemClick(root.value);

const clickDirectory = (directory, element) => {
  store.directory = directory;

  emit('directory-clicked', directory);

  listItemSelector(element);
}

onMounted(getDirectories);

onUpdated(directoryClick);
</script>

<template>
  <div v-if="directories && directories.length > 0" style="height: inherit">
    <div class="card">
      <div class="card-header">Directories</div>

      <div class="card-body">
        <h5 class="card-title">List of results</h5>

        <p class="card-text">Click on a directory link to check status</p>
      </div>

      <ul class="list-group list-group-flush" style="overflow-y: auto" ref="root">
        <li class="list-group-item" v-for="directory in directories">
          <a href="" @click.prevent="clickDirectory(directory, $event.target)" class="card-link">{{ directory }}</a>
        </li>
      </ul>

      <div class="card-body"></div>
    </div>
  </div>

  <div v-else style="height: inherit">
    <h3>No results</h3>
  </div>
</template>