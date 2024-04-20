const defaultListItemClick = (element, isUpdate = true) => {
  if (element != null && isUpdate) {
    const activeListItem = element.querySelector('.active');

    if (activeListItem == null) {
      const items = element.querySelectorAll('li');

      if (items != null && items.length > 0) {
        const firstLi = Array.from(items)[0];

        const firstA = firstLi.querySelector('a');

        firstA.click();
      }
    } else {
      deActivateListItem(activeListItem);
    }
  }
}

const listItemSelector = element => {
  const activeItem = element.closest('ul').querySelector('li.active');

  if (activeItem != null) {
    deActivateListItem(activeItem);
  }

  element.classList.add('text-white');

  element.closest('li').classList.add('active');
}

const deActivateListItem = element => {
  element.classList.remove('active');

  element.querySelector('a').classList.remove('text-white');
}

export {defaultListItemClick, listItemSelector};