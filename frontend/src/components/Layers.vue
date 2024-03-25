<script>
import axios from 'axios';
import {ref} from 'vue';

export default {
  name: 'Layers',
  props: ['directory', 'image'],
  data() {
    return {
      layers: ref([]),
      original: ref({}),
      result: ref({}),
      labels: ref([])
    }
  },
  methods: {
    getLayers() {
      axios.get(`/results/${this.directory}?image=${this.image}`)
        .then(res => {
          const data = res.data;

          this.layers = data.layers;
          this.original = data.original;
          this.result = data.output;
        })
        .catch(error => console.error(error));
    },
    getLabels() {
      axios.get(`/labels/${this.directory}`)
        .then(res => {
          this.labels = res.data;
        })
        .catch(error => console.error(error));
    },
    setLabel() {
      this.resetLabelOptions();

      document
        .querySelectorAll('.form-select')
        .forEach(select => {
          if (select.value !== '') {
            document
              .querySelectorAll(`.form-select option[value^=${select.value}]`)
              .forEach(option => option.disabled = true);
          }
        });
    },
    finish() {
      let noLabels = [];

      document
        .querySelectorAll('.form-select')
        .forEach(select => {
          if (!select.value) {
            noLabels.push(select.id)
          }
        });

      if (noLabels.length > 0) {
        alert(`Pending layer(s) # [${noLabels}]`)
        return;
      }

      axios.post(`/labels/${this.directory}`, {
        layers: this.layers
      })
        .then(() => {
          console.log('Return to directory page');
          this.cancel();
        })
        .catch(error => console.error(error));
    },
    cancel() {
      window.location.href = `/results/${this.directory}`;
    },
    hardReset(element) {
      element.form.reset();

      this.resetLabelOptions();

      this.layers.forEach(layer => layer.label = '');
    },
    resetLabelOptions() {
      document
        .querySelectorAll('.form-select option')
        .forEach(option => option.disabled = false);
    }
  },
  created() {
    this.getLayers();
    this.getLabels();
  },
}
</script>

<template>
  <div>
    <h3>Resources for labelling layers</h3>
    <p>Select labels from the list</p>
  </div>
  <div class="row justify-content-start">
    <div class="col-auto">
      <table class="table table-hover table-bordered w-auto al" v-if="layers && layers.length > 0">
        <thead>
        <tr>
          <th scope="col">Image</th>
          <th scope="col">Result</th>
        </tr>
        </thead>
        <tbody>
        <tr>
          <th class="text-center">
            <img :src="original.url" alt="" class="img-fluid" :title=original.title>
          </th>
          <th class="text-center">
            <img :src="result.url" alt="" class="img-fluid" :title=result.title>
          </th>
        </tr>
        </tbody>
      </table>
    </div>
  </div>

  <form action="">
    <div class="row justify-content-start">
      <div class="col-auto">
        <table class="table table-hover table-bordered w-auto" v-if="layers && layers.length > 0">
          <thead>
          <tr>
            <th scope="col">#</th>
            <th scope="col">Layer</th>
            <th scope="col">Label</th>
          </tr>
          </thead>
          <tbody>
          <tr v-for="(layer, index) in layers" :key="index">
            <th scope="row" class="text-center">{{ ++index }}</th>
            <td class="text-center">
              <img :src="layer.source.url" alt="" class="img-fluid" :title=layer.source.title>
            </td>
            <td>
              <select class="form-select" size="3" aria-label="Select label" style="overflow-y:hidden"
                      @change="setLabel($event.target.value, index)" :id=index v-model=layer.label>
                <option v-for="label in labels" :value=label.value>{{ label.type }}</option>
              </select>
            </td>
          </tr>
          </tbody>
        </table>

        <div class="float-end ps-2">
          <button type="button" class="btn btn-primary" @click="finish">Finish</button>
        </div>
        <div class="float-end ps-2">
          <button type="reset" class="btn btn-secondary" @click.prevent="hardReset($event.target)">Reset</button>
        </div>
        <div class="float-end ps-2">
          <button type="button" class="btn btn-dark" @click="cancel">Cancel</button>
        </div>
      </div>
    </div>
  </form>
</template>