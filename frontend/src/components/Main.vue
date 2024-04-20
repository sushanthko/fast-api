<script setup>
import Home from '@/components/Directories.vue';
import Results from '@/components/Images.vue';
import Layers from '@/components/Layers.vue';
import {ref} from 'vue';

const triggered_directory = ref('');
const triggered_image = ref(0);
const updated_status = ref('');
</script>

<template>
  <div class="card" style="height: 100%">
    <div class="card-body" style="height: 100%">
      <div class="align-items-start row" style="height: 100%">
        <div class="col-3" style="height: 100%">
          <div style="max-height: 50%">
            <Home @directory-clicked="directory => triggered_directory = directory"/>
          </div>

          <div style="height: inherit; max-height: 50%">
            <Results :triggered="triggered_directory" @image-clicked="image => triggered_image = image"
                     :updated="updated_status" @reset-status="() => updated_status = ''"/>
          </div>
        </div>

        <div class="col" style="height: inherit">
          <Layers :triggered="triggered_image" @layer-labelled="status => updated_status = status"/>
        </div>
      </div>
    </div>
  </div>
</template>
