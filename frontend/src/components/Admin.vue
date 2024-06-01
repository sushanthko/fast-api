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
const segmentDirectory = ref('');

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
const showSaveLabels = ref(false);
const saveLabelText = ref(false);

const addLabel = element => {
  const cardBody = element.closest('.card-body');

  const labelValue = cardBody.querySelector('input').value;

  if (labelValue && !labels.value.includes(labelValue.trim().toLowerCase())) {

    labels.value.push(labelValue.trim().toLowerCase());

    label.value = '';

    showSaveLabels.value = true;
  }
}

const removeLabel = label => {
  labels.value = labels.value.filter(item => label !== item);

  showSaveLabels.value = true;
}

const labelDirectory = ref('');

const saveLabels = element => {
  const cardBody = element.closest('.card-body');

  const directory = cardBody.querySelector('select').value;

  if (labels.value.length === 0 && initialLabels.count === 0) {
    console.log('Nothing to save');

    return;
  }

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

const initialLabels = reactive({count: 0});

const loadLabels = element => {
  const cardBody = element.closest('.card-body');

  const directory = cardBody.querySelector('select').value;

  if (directory) {
    labels.value = [];

    axios.get(`/labels/${directory}`)
      .then(res => {
        const data = res.data;

        data.forEach(label => labels.value.push(label.value));

        initialLabels.count = data.length;
      })
      .catch(error => console.error(error));

    showSaveLabels.value = false;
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

  axios.get(`/admin/files/${directory}`)
    .then(res => {
      dataFile.value = '';

      files.value = [];

      res.data.forEach(file => files.value.push(file));
    })
    .catch(error => console.error(error));
}

const loadData = element => {
  const file = element.value;

  axios.get(`/data/${dataDirectory.value}?file=${file}`)
    .then(res => {
      formData.file = '';
      formData.identifier = '';
      formData.meta = '';
      formData.description = '';

      const data = res.data;

      if (data) {
        formData.file = data.file;
        formData.identifier = data.identifier;
        formData.meta = data.meta;
        formData.description = data.description;
      } else {
        formData.file = file;
      }
    })
    .catch(error => console.error(error));
}

const saveDataText = ref(false);

const saveData = element => {
  const cardBody = element.closest('.card-body');

  axios.post(`/data/${dataDirectory.value}`, formData)
    .then(res => {
      cardBody.querySelector('.card-text').innerText = res.data;

      saveDataText.value = true;

      setTimeout(() => saveDataText.value = false, 5000);

    })
    .catch(error => console.error(error));
}

onMounted(getDirectories)
</script>

<template>
  <div class="card" style="height: inherit">
    <div class="card-header">Admin</div>

    <div class="card-body">
      <h5 class="card-title">Image Segmentation</h5>

      <div class="card-text" v-show="segmentText"></div>

      <div class="row">
        <div class="col-2">

          <label for="select-directory" class="form-label">Select directory</label>

          <select id="select-directory" class="form-select" size="3" aria-label="Select directory"
                  v-model="segmentDirectory">
            <option v-for="directory in directories" :value=directory>{{ directory }}</option>
          </select>
        </div>

        <div class="col-2 position-relative" v-if="segmentDirectory">
          <div class="position-absolute bottom-0 start-0">
            <button class="btn btn-primary" @click="segment($event.target)">Segment</button>
          </div>
        </div>
      </div>
    </div>

    <span class="border-bottom"></span>

    <div class="card-body">
      <h5 class="card-title">Create Labels</h5>

      <div class="card-text" v-show="saveLabelText"></div>

      <div class="row">
        <div class="col-2">
          <label for="label-directory" class="form-label">Select directory</label>

          <select id="label-directory" class="form-select" size="3" aria-label="Select directory"
                  v-model="labelDirectory" @change="loadLabels($event.target)">
            <option v-for="directory in directories" :value=directory>{{ directory }}</option>
          </select>
        </div>

        <div class="col" v-if="labelDirectory">
          <div class="row">
            <div class="col-4">
              <label for="add-label" class="form-label">Add label</label>

              <input id="add-label" class="form-control" v-model="label" @keyup.enter="addLabel($event.target)"
                     placeholder="Press Enter to add a label" :disabled="labelDirectory.trim().length === 0">
            </div>

            <div class="col-2 position-relative">
              <div class="position-absolute bottom-0 start-0">
                <button class="btn btn-primary" @click="saveLabels($event.target)" v-show="showSaveLabels">
                  Save
                </button>
              </div>
            </div>

            <!--            <div class="col-3">-->
            <!--              <div class="float-end">-->
            <!--                <button class="btn btn-primary" @click="saveLabels($event.target)" v-show="showSaveLabels">-->
            <!--                  Save-->
            <!--                </button>-->
            <!--              </div>-->
            <!--            </div>-->

            <!--            <div class="col position-relative">-->
            <!--              <div class="position-absolute bottom-0 start-0">-->
            <!--                <span class="badge rounded-pill text-bg-info mx-2 text-uppercase" v-for="label in labels"-->
            <!--                      @click="removeLabel(label)">{{ label }}<span class="mx-2 btn-close"></span>-->
            <!--                </span>-->
            <!--              </div>-->
            <!--            </div>-->
          </div>

          <div class="row">
            <div class="col">
              <!--              <div class="position-absolute bottom-0 start-0">-->
              <span class="badge rounded-pill text-bg-info me-2 text-uppercase" v-for="label in labels"
                    @click="removeLabel(label)">{{ label }}<span class="mx-2 btn-close"></span>
                </span>
              <!--              </div>-->
            </div>
            <!--            <div class="col-3">-->
            <!--              <div class="float-end">-->
            <!--                <button class="btn btn-primary" @click="saveLabels($event.target)" v-show="showSaveLabels">-->
            <!--                  Save-->
            <!--                </button>-->
            <!--              </div>-->
            <!--            </div>-->
          </div>
        </div>
      </div>
    </div>

    <span class="border-bottom"></span>

    <div class="card-body" style="height: 50%">
      <h5 class="card-title">Image Data</h5>

      <div class="card-text" v-show="saveDataText"></div>

      <div class="row">
        <div class="col-2">
          <label for="input-directory" class="form-label">Select directory</label>

          <select id="input-directory" class="form-select" size="3" aria-label="Select directory"
                  v-model="dataDirectory" @change="getFiles($event.target)">
            <option v-for="directory in directories" :value=directory>{{ directory }}</option>
          </select>
        </div>

        <div class="col-2" v-if="files && files.length >0">
          <label for="input-file" class="form-label">Select file</label>

          <select id="input-file" class="form-select" size="3" aria-label="Select file"
                  v-model="dataFile" @change="loadData($event.target)">
            <option v-for="file in files" :value=file>{{ file }}</option>
          </select>
        </div>

        <div class="col-3" v-if="dataFile">
          <label for="input-form-file" class="form-label">File</label>
          <input id="input-form-file" class="form-control" v-model="formData.file" readonly>

          <label for="input-form-identifier" class="form-label">Identifier</label>
          <input id="input-form-identifier" class="form-control" v-model="formData.identifier" required>

<!--          <label for="input-form-meta" class="form-label">Metadata</label>-->
<!--          <input id="input-form-meta" class="form-control" v-model="formData.meta">-->

          <label for="input-form-description" class="form-label">Description</label>
          <input id="input-form-description" class="form-control" v-model="formData.description">
        </div>

        <!--          <div class="float-end">-->
        <!--            <button class="btn btn-primary" @click="saveData($event.target)">Save</button>-->
        <!--          </div>-->

        <div class="col-2 position-relative" v-if="dataFile">
          <div class="position-absolute bottom-0 start-0">
            <button class="btn btn-primary" @click="saveData($event.target)">Save</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>