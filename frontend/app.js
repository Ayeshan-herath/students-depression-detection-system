const categories = {
  Gender: ['Gender', ['Female', 'Male']],
  Family_background: ['Family background', ['Middle class', 'Lower Middle class', 'Rich class']],
  Relationship_status: ['Relationship status', ['Single', 'In a Relationship', 'Complicated']],
  Marital_status: ['Marital status', ['Unmarried', 'Married', 'Separated']],
  Living_style: ['Living arrangement', ['Bachelor', 'Family']],
  friend_circle: ['Friend circle', ['Yes', 'No']],
  Home_division: ['Home division', ['Dhaka', 'Khulna', 'Rajshahi', 'Sylhet', 'Chittagong', 'Rangpur', 'Barisal', 'Mymensingh']]
};
const example = {Age:22, Current_semester:5, CGPA:3.4, Cost_without_study:9500, Gender:'Female', Family_background:'Middle class', Relationship_status:'Single', Marital_status:'Unmarried', Living_style:'Family', friend_circle:'Yes', Home_division:'Dhaka'};
const form = document.querySelector('#profile');
const errorBox = document.querySelector('#error');
const submit = document.querySelector('#predict');
const submitText = document.querySelector('#predict-text');
for (const [name, [title, values]] of Object.entries(categories)) {
  const label = document.createElement('label');
  label.textContent = title;
  const select = document.createElement('select');
  select.name = name;
  select.add(new Option('Select or leave blank', ''));
  for (const value of values) select.add(new Option(value, value));
  label.append(select);
  document.querySelector('#category-fields').append(label);
}
let requestVersion = 0;
let latestResult = null;
function updateCompletion() {
  const count = [...new FormData(form).values()].filter(value => value.trim() !== '').length;
  document.querySelector('#completion-count').textContent = `${count} of 11`;
}
function clearResult() {
  requestVersion++;
  latestResult = null;
  document.querySelector('#result').hidden = true;
  document.querySelector('#empty').hidden = false;
  document.querySelector('#result-status').textContent = 'Awaiting input';
  document.querySelector('#copy-text').textContent = 'Copy research result';
  errorBox.hidden = true;
  updateCompletion();
}
form.addEventListener('input', clearResult);
form.addEventListener('change', clearResult);
form.addEventListener('reset', () => { clearResult(); setTimeout(updateCompletion, 0); });
document.querySelector('#example').addEventListener('click', () => {
  for (const [name, value] of Object.entries(example)) form.elements.namedItem(name).value = value;
  clearResult();
});
document.querySelectorAll('a[href="#methodology"]').forEach(link => link.addEventListener('click', () => {
  document.querySelector('#methodology').open = true;
}));
document.querySelector('#methodology').addEventListener('toggle', event => {
  document.querySelector('.expand-label').textContent = event.currentTarget.open ? 'Close methodology −' : 'Explore methodology +';
});
document.querySelector('#copy-result').addEventListener('click', async () => {
  if (!latestResult) return;
  const text = `MindScope | Research prediction\nDataset label: ${latestResult.predicted_dataset_label}\nUncalibrated model score for Yes: ${(latestResult.model_score_yes * 100).toFixed(1)}%\n${latestResult.notice}\n${latestResult.warnings.join('\n')}`;
  try {
    await navigator.clipboard.writeText(text);
    document.querySelector('#copy-text').textContent = 'Copied with research context';
  } catch {
    document.querySelector('#copy-text').textContent = 'Copy unavailable in this browser';
  }
});
form.addEventListener('submit', async event => {
  event.preventDefault();
  clearResult();
  const version = requestVersion;
  const record = {};
  for (const [name, value] of new FormData(form)) record[name] = value.trim() === '' ? null : value;
  submit.disabled = true;
  submitText.textContent = 'Generating…';
  document.querySelector('#result-status').textContent = 'Processing';
  form.setAttribute('aria-busy', 'true');
  try {
    const response = await fetch('/api/predict', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(record)});
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'Prediction could not be completed.');
    if (version !== requestVersion) return;
    latestResult = data;
    document.querySelector('#label').textContent = data.predicted_dataset_label;
    const percent = (data.model_score_yes * 100).toFixed(1) + '%';
    document.querySelector('#score').textContent = percent;
    document.querySelector('#score-fill').style.width = percent;
    const list = document.querySelector('#warning-list');
    list.replaceChildren();
    for (const warning of data.warnings) {
      const item = document.createElement('li');
      item.textContent = warning;
      list.append(item);
    }
    document.querySelector('#warnings').hidden = data.warnings.length === 0;
    document.querySelector('#empty').hidden = true;
    document.querySelector('#result').hidden = false;
    document.querySelector('#result-status').textContent = 'Complete';
  } catch (error) {
    if (version !== requestVersion) return;
    document.querySelector('#result-status').textContent = 'Awaiting input';
    errorBox.textContent = error instanceof TypeError ? 'Cannot reach the local server. Start it with: python -m frontend.server' : error.message;
    errorBox.hidden = false;
  } finally {
    submit.disabled = false;
    submitText.textContent = 'Generate prediction';
    form.removeAttribute('aria-busy');
  }
});
