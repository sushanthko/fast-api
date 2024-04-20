<script setup>
import axios from 'axios';
import {onMounted, ref} from 'vue';

const directories = ref([]);

const getDirectories = () => {
  axios.get('/admin/directories')
    .then(res => {
      directories.value = [];

      res.data.forEach(directory => directories.value.push(directory));
    })
    .catch(error => console.error(error));
}

const segmentText = ref(false);

const segment = element => {
  const cardBody = element.closest('.card-body');

  const directory = cardBody.querySelector('select').value;

  if (directory && confirm(`Proceed to segment [${directory}] directory?`)) {
    axios.get(`/segment/${directory}`)
      .then(res => {
        cardBody.querySelector('.card-text').innerText = res.data;

        segmentText.value = true;

        setTimeout(() => segmentText.value = false, 5000);
      })
      .catch(error => console.error(error));
  }
}

onMounted(getDirectories)
</script>

<template>
  <div class="card">
    <div class="card-header">Admin</div>

    <div class="card-body">
      <h5 class="card-title">Image Segmentation</h5>

      <div class="card-text" v-show="segmentText"></div>

      <label for="select-directory">Select directory</label>

      <select id="select-directory" class="form-select" size="3" aria-label="Select directory" style="max-width: 10%">
        <option v-for="directory in directories" :value=directory>{{ directory }}</option>
      </select>

      <button class="btn btn-primary" @click="segment($event.target)">Segment</button>
    </div>

    <div class="card-body"></div>

    <div class="card-body"></div>
  </div>
</template>