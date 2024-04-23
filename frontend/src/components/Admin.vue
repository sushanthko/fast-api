<script setup>
import axios from 'axios';
import {onMounted, reactive, ref} from 'vue';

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

const labels = ref([]);
const label = ref('');
const saveLabelsDisabled = ref(true);
const saveLabelText = ref(false);

const addLabel = element => {
  const cardBody = element.closest('.card-body');

  const labelValue = cardBody.querySelector('input').value;

  if (labelValue && !labels.value.includes(labelValue.trim().toLowerCase())) {

    labels.value.push(labelValue.trim().toLowerCase());

    label.value = '';

    saveLabelsDisabled.value = false;
  }
}

const removeLabel = label => {
  labels.value = labels.value.filter(item => label !== item);

  saveLabelsDisabled.value = false;
}

const labelDirectory = ref('');

const saveLabels = element => {
  const cardBody = element.closest('.card-body');

  const directory = cardBody.querySelector('select').value;

  if (directory) {
    const save = confirm(`Save labels for [${directory}] directory?`);

    if (save) {
      let status = null;

      axios.get(`status/${directory}`)
        .then(res => {
            status = res.data;

            if (status &&
              !confirm(`Processing status of [${directory}] directory is [${status}] and will be reset. Proceed?`)) {
              return;
            }

            axios.post(`/labels/${directory}`, labels.value)
              .then(res => {
                cardBody.querySelector('.card-text').innerText = res.data;

                saveLabelText.value = true;

                setTimeout(() => saveLabelText.value = false, 5000);
              })
              .catch(error => console.error(error));

          }
        )
        .catch(error => console.error(error));
    }
  }
}

const loadLabels = element => {
  const cardBody = element.closest('.card-body');

  const directory = cardBody.querySelector('select').value;

  if (directory) {
    labels.value = [];

    axios.get(`/labels/${directory}`)
      .then(res => res.data.forEach(label => labels.value.push(label.value)))
      .catch(error => console.error(error));

    saveLabelsDisabled.value = true;
  }
}

const files = ref([]);
const dataDirectory = ref('');
const dataFile = ref('');
const formData = reactive({
  file: '',
  identifier: '',
  description: '',
  meta: ''
})

const getFiles = element => {
  const directory = element.value;

  axios.get(`/admin/inputs/${directory}`)
    .then(res => {
      files.value = [];

      res.data.forEach(file => files.value.push(file));
    })
    .catch(error => console.error(error));
}

const loadFile = element => {
  const file = element.value;

  axios.get(`/data/${dataDirectory.value}?file=${file}`)
    .then(res => console.log(res.data))
    .catch(error => console.error(error));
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

    <div class="card-body">
      <h5 class="card-title">Create Labels</h5>

      <div class="card-text" v-show="saveLabelText"></div>

      <label for="label-directory">Select directory</label>

      <select id="label-directory" class="form-select" size="3" aria-label="Select directory" style="max-width: 10%"
              v-model="labelDirectory" @change="loadLabels($event.target)">
        <option v-for="directory in directories" :value=directory>{{ directory }}</option>
      </select>

      <label for="add-label">Add label</label>

      <input id="add-label" class="form-input" style="max-width: 20%" v-model="label"
             @keyup.enter="addLabel($event.target)" placeholder="Press Enter to add a label"
             :disabled="labelDirectory.trim().length === 0">

      <span class="badge rounded-pill text-bg-info mx-2 text-uppercase" v-for="label in labels"
            @click="removeLabel(label)">{{ label }}<span class="mx-2 btn-close"></span>
      </span>
      <br>
      <button class="btn btn-primary" @click="saveLabels($event.target)"
              :disabled="saveLabelsDisabled">Save
      </button>
    </div>

    <div class="card-body">
      <h5 class="card-title">Image Data</h5>

      <!--      <div class="card-text" v-show="saveDataText"></div>-->

      <div class="row">
        <div class="col-2">
          <label for="input-directory">Select directory</label>

          <select id="input-directory" class="form-select" size="3" aria-label="Select directory"
                  v-model="dataDirectory" @change="getFiles($event.target)">
            <option v-for="directory in directories" :value=directory>{{ directory }}</option>
          </select>
        </div>

        <div class="col-2" v-if="files && files.length >0">
          <label for="input-file">Select file</label>

          <select id="input-file" class="form-select" size="3" aria-label="Select file"
                  v-model="dataFile" @change="loadFile($event.target)">
            <option v-for="file in files" :value=file>{{ file }}</option>
          </select>
        </div>
      </div>

      <div class="row">
        <div class="col">
          <form id="input-form" class="form">
            <input v-model="formData.file" disabled>

            <input v-model="formData.identifier">

            <input v-model="formData.meta">

            <input v-model="formData.description">
          </form>
        </div>
      </div>

      <br>

      <!--      <button class="btn btn-primary" @click="saveData($event.target)"-->
      <!--              :disabled="saveImagesDisabled">Save-->
      <!--      </button>-->
    </div>
  </div>
</template>