<script>
import axios from 'axios';
import Results from "@/components/Results.vue";

export default {
  name: 'Home',
  components: {Results},
  data() {
    return {
      directories: []
    };
  },
  methods: {
    getDirectories() {
      axios.get('/directories')
        .then(res => this.directories = res.data)
        .catch(error => console.error(error));
    },
  },
  created() {
    this.getDirectories();
  },
};
</script>

<template>
  <div v-if="directories && directories.length > 0">
    <div>
      <h3>List of results</h3>
      <p>Click the link to check status</p>
    </div>
    <table class="table w-auto table-hover table-bordered">
      <thead>
      <tr>
        <th scope="col">#</th>
        <th scope="col" class="text-center">Directory</th>
      </tr>
      </thead>
      <tbody>
      <tr v-for="(directory, index) in directories">
        <th scope="row">{{ ++index }}</th>
        <td class="text-center">
          <router-link :to="{name: 'Results', params:{directory: directory}}">{{ directory }}</router-link>
        </td>
      </tr>
      </tbody>
    </table>
  </div>
  <div v-else>
    <h3>No results</h3>
  </div>
</template>