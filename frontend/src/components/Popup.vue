<script setup>
import {onMounted, ref} from 'vue';

const imageModal = ref(null);

onMounted(() => {
  if (imageModal.value !== null) {
    const modal = imageModal.value;

    modal.addEventListener('show.bs.modal', event => {

      const link = event.relatedTarget;

      const imageSrc = link.getAttribute('data-bs-url');
      const imageTitle = link.getAttribute('data-bs-title');

      const modalTitle = modal.querySelector('.modal-title')
      const modalBodyImage = modal.querySelector('.modal-body img');

      modalTitle.textContent = link.innerText;

      modalBodyImage.src = imageSrc;
      modalBodyImage.title = imageTitle;
    });
  }
});
</script>
<template>
  <div class="modal modal-lg fade" id="imageModal" tabindex="-1" aria-labelledby="imageModalLabel" aria-hidden="true"
       ref="imageModal">
    <div class="modal-dialog">
      <div class="modal-content">
        <div class="modal-header">
          <h1 class="modal-title fs-5" id="imageModalLabel">Modal title</h1>
          <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
        </div>

        <div class="modal-body">
          <img src="" alt="" class="img-fluid card-img" title="">
        </div>
      </div>
    </div>
  </div>
</template>