<script setup>
import axios from 'axios';
import {onUpdated, ref, watch} from 'vue';
import store from '@/store/index.js';
import Popup from '@/components/Popup.vue';
import {defaultListItemClick, listItemSelector} from '@/util/index.js';

const layers = ref([]);
const original = ref({});
const result = ref({});
const layer = ref({});

let labels = [];

const getLayers = () => {
  axios.get(`/results/${store.directory}?image=${store.image}`)
    .then(res => {
      const data = res.data;

      layers.value = []
      data.layers.forEach(layer => layers.value.push(layer));

      original.value = data.original;
      result.value = data.output;
    })
    .catch(error => console.error(error));
};

const getLabels = () => {
  axios.get(`/labels/${store.directory}`)
    .then(res => {
      labels = res.data;
    })
    .catch(error => console.error(error));
};

const props = defineProps({
  triggered: {type: Number}
});

const setLabel = element => {
  let isDuplicateLabel = false;
  let duplicateLabelLayer = ''

  // Todo: Test 'document' access issues
  document
    .querySelectorAll('#layer-list .badge')
    .forEach(span => {

      if (span.innerText.toLowerCase() === element.value) {
        const layer = span.closest('li').querySelector('.card-link').innerText;

        isDuplicateLabel = true;

        duplicateLabelLayer = layer;
      }
    });

  if (isDuplicateLabel) {
    alert(`Label selected for Layer ${duplicateLabelLayer}`);

    return;
  }

  isUpdate.value = false;

  layer.value.label = element.value;

  document.getElementById('finish-button').disabled = false;
};

const finish = () => {
  let noLabels = [];

  document
    .querySelectorAll('#layer-list .badge')
    .forEach(span => {
      if (span.innerText === '') {
        const layer = span.closest('li').querySelector('.card-link').innerText;

        noLabels.push(layer)
      }
    });

  if (noLabels.length > 0) {
    alert(`Pending layer(s) [${noLabels}]`);
    return;
  }

  axios.post(`/process/${store.directory}`, {
    layers: layers.value
  })
    .then(res => {
      emit('layer-labelled', res.data.status);

      document.getElementById('finish-button').disabled = true;
    })
    .catch(error => console.error(error));
};


const isUpdate = ref(true);

const hardReset = () => {
  document.getElementById('label-form').reset();

  layers.value.forEach(layer => layer.label = '');
};

watch(
  () => props.triggered,
  () => {
    if (props.triggered > 0) {
      getLayers();
      getLabels();

      isUpdate.value = true;
    } else if (props.triggered === -1) {
      layers.value = [];
    }
  }
);

const emit = defineEmits(['layer-labelled']);

const cardRef = ref(null);

const clickLayer = (active, element) => {
  if (cardRef.value != null) {
    isUpdate.value = false;

    layer.value = active;

    const card = cardRef.value;

    const cardHeader = card.querySelector('.card-header');
    const cardImageBody = card.querySelector('.card-img');
    const cardSelect = card.querySelector('.form-select');

    cardHeader.textContent = `Layer ${element.innerText}`;

    cardImageBody.src = active.source.url;
    cardImageBody.title = active.source.title;

    cardSelect.value = active.label;

    const selectId = active.source.id;

    cardSelect.id = selectId;

    const label = cardSelect.closest('div').querySelector('label');

    label.setAttribute('for', selectId);

    listItemSelector(element);
  }
}

const root = ref(null);

const defaultLayerClick = () => defaultListItemClick(root.value, isUpdate.value);

onUpdated(defaultLayerClick);
</script>

<template>
  <div v-if="layers && layers.length > 0" style="height: inherit">
    <div class="row" style="height: inherit">
      <div class="col-3">
        <div class="card">
          <div class="card-body">
            <h5 class="card-title">Resources for labelling layers</h5>
          </div>

          <ul class="list-group list-group-flush">
            <li class="list-group-item">
              <a class="card-link" href="" data-bs-toggle="modal" data-bs-target="#imageModal"
                 :data-bs-url=original.url :data-bs-title=original.title>Image</a>
            </li>

            <li class="list-group-item">
              <a class="card-link" href="" data-bs-toggle="modal" data-bs-target="#imageModal"
                 :data-bs-url=result.url :data-bs-title=result.title>Result</a>
            </li>
          </ul>

          <div class="card-body">
            <Popup/>
          </div>
        </div>

        <div class="card">
          <div class="card-header">Layers</div>

          <div class="card-body">

            <h5 class="card-title">List of layers</h5>

            <p class="card-text">Click on a layer and select labels from the list</p>
          </div>

          <ul class="list-group list-group-flush" style="overflow-y: auto" ref="root" id="layer-list">
            <li class="list-group-item" v-for="(layer, index) in layers" :key="index">
              <span>
                <a class="card-link" href="" @click.prevent="clickLayer(layer, $event.target)">#{{ ++index }}</a>
              </span>

              <span class="badge rounded-pill text-bg-info mx-2 text-uppercase">{{ layer.label }}</span>
            </li>
          </ul>

          <div class="card-body">
            <div class="float-start">
              <button type="button" class="btn btn-primary" @click="finish" id="finish-button" disabled>Finish</button>
            </div>

            <div class="float-start ps-2">
              <button type="reset" class="btn btn-secondary" @click.prevent="hardReset">Reset</button>
            </div>
          </div>
        </div>
      </div>

      <div class="col" style="height: inherit">
        <form action="" style="height: inherit" id="label-form">
          <div class="card" ref="cardRef">
            <div class="card-header"></div>

            <div class="card-body">
              <div class="row">
                <div class="col">
                  <img src="" alt="" class="img-fluid card-img" title="">
                </div>

                <div class="col-2">
                  <label for="">Label</label>
                  <select class="form-select" size="3" aria-label="Select label" style="overflow-y:hidden"
                          @change="setLabel($event.target)" id="" :value="layer.label">

                    <option v-for="label in labels" :value=label.value>{{ label.type }}</option>
                  </select>
                </div>
              </div>
            </div>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>
