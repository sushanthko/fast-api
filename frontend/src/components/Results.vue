<script>
import axios from 'axios';
import {ref} from 'vue';

export default {
  name: 'Results',
  props: ['directory'],
  data() {
    return {
      status: '',
      images: ref([]),
    }
  },
  methods: {
    getResults() {
      axios.get(`/results/${this.directory}`)
        .then(res => {
          const data = res.data;

          this.status = data.status;
          this.images = data.images;
        })
        .catch(error => console.error(error));
    },
    cancel() {
      window.location.href = '/';
    },
    process() {
      axios.get(`/process/${this.directory}`)
        .then(() => {
          window.location.reload();
        })
        .catch(error => console.error(error));
    }
  },
  created() {
    this.getResults();
  },
}
</script>

<template>
  <div v-if="status === 'To label'">
    <h3>Status: <span>{{ status }}</span></h3>
    <p>Click the link to label the layers</p>
  </div>
  <div v-else>
    <h3>Status: <span>{{ status }}</span></h3>
  </div>

  <table class="table table-hover table-bordered w-auto" v-if="images && images.length > 0">
    <thead>
    <tr>
      <th scope="col">#</th>
      <th scope="col" class="text-center">Image File</th>
    </tr>
    </thead>
    <tbody>
    <tr v-for="(image, index) in images" :key="index">
      <th scope="row">{{ ++index }}</th>
      <td class="text-center">
        <router-link :to="{name: 'Layers', params:{directory: directory, image: image.id}}">
          {{ image.file }}
        </router-link>
      </td>
    </tr>
    </tbody>
  </table>

  <div class="float-start">
    <button type="button" class="btn btn-dark" @click="cancel">Back to results</button>
  </div>
  <div class="float-start ps-2" v-if="status === 'Unprocessed'">
    <button type="button" class="btn btn-primary" @click="process">Process</button>
  </div>
</template>