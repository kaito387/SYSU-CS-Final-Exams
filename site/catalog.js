const search = document.querySelector('#search');
const semester = document.querySelector('#semester');
const course = document.querySelector('#course');
const reset = document.querySelector('#reset');
const count = document.querySelector('#result-count');
const empty = document.querySelector('#empty');

const normalize = (value) => value.normalize('NFKC').toLocaleLowerCase();
const sections = Array.from(document.querySelectorAll('.semester'), (section) => ({
  element: section,
  name: section.dataset.semester,
  groups: Array.from(section.querySelectorAll('.course'), (group) => ({
    element: group,
    name: group.dataset.course,
    count: group.querySelector('.course-count'),
    rows: Array.from(group.querySelectorAll('.material'), (row) => ({
      element: row,
      text: normalize(row.dataset.search),
    })),
  })),
}));

function updateCourses() {
  const selected = course.value;
  const names = new Set();

  for (const section of sections) {
    if (!semester.value || semester.value === section.name) {
      for (const group of section.groups) names.add(group.name);
    }
  }

  const ordered = [...names].sort((a, b) => a.localeCompare(b, 'zh-CN'));
  course.replaceChildren(new Option('全部课程', ''), ...ordered.map((name) => new Option(name, name)));
  if (names.has(selected)) course.value = selected;
}

let previousOpen = null;

function filter() {
  const terms = normalize(search.value).trim().split(/\s+/).filter(Boolean);
  const expandMatches = terms.length > 0 || Boolean(course.value);
  const filtering = expandMatches || Boolean(semester.value);
  let matches = 0;

  if (expandMatches && previousOpen === null) {
    previousOpen = new Set(sections.flatMap(({ groups }) =>
      groups.filter(({ element }) => element.open).map(({ element }) => element)
    ));
  }

  for (const section of sections) {
    let sectionMatches = 0;
    const semesterMatches = !semester.value || semester.value === section.name;

    for (const group of section.groups) {
      let groupMatches = 0;
      const courseMatches = !course.value || course.value === group.name;

      for (const row of group.rows) {
        const visible = semesterMatches && courseMatches && terms.every((term) => row.text.includes(term));
        row.element.hidden = !visible;
        if (visible) groupMatches++;
      }

      group.count.textContent = `${groupMatches} 份`;
      group.element.hidden = groupMatches === 0;
      if (expandMatches) group.element.open = groupMatches > 0;
      else if (previousOpen !== null) group.element.open = previousOpen.has(group.element);
      sectionMatches += groupMatches;
    }

    section.element.hidden = sectionMatches === 0;
    matches += sectionMatches;
  }

  if (!expandMatches) previousOpen = null;
  count.textContent = `${matches} 份资料`;
  empty.hidden = matches > 0;
  reset.hidden = !filtering;
}

search.addEventListener('input', filter);
semester.addEventListener('change', () => {
  updateCourses();
  filter();
});
course.addEventListener('change', filter);
reset.addEventListener('click', () => {
  search.value = '';
  semester.value = '';
  course.value = '';
  updateCourses();
  filter();
  search.focus();
});

updateCourses();
filter();
document.querySelector('.controls').hidden = false;
