const form = document.querySelector('#prediction-form');

if (form) {
    const radios = [...form.querySelectorAll('input[name="vehicle_preset"]')];
    const fields = ['mpg', 'cylinders', 'displacement', 'acceleration', 'model_year'];
    const datasetKeys = {
        mpg: 'mpg',
        cylinders: 'cylinders',
        displacement: 'displacement',
        acceleration: 'acceleration',
        model_year: 'modelYear',
    };
    const units = {
        mpg: ' MPG',
        cylinders: ' سلندر',
        displacement: ' in³',
        acceleration: ' ثانية',
        model_year: '',
    };
    let applyingPreset = false;

    const updateOutput = (field) => {
        const input = document.querySelector(`#${field}`);
        const output = document.querySelector(`#value-${field}`);
        if (input && output) output.textContent = `${input.value}${units[field]}`;
    };

    const markCustom = () => {
        if (!applyingPreset) document.querySelector('#selection-mode').textContent = 'إعداد مخصص';
    };

    fields.forEach((field) => {
        const input = document.querySelector(`#${field}`);
        input?.addEventListener('input', () => {
            updateOutput(field);
            markCustom();
        });
        updateOutput(field);
    });

    radios.forEach((radio) => {
        radio.addEventListener('change', () => {
            if (!radio.checked) return;
            applyingPreset = true;

            fields.forEach((field) => {
                const input = document.querySelector(`#${field}`);
                input.value = radio.dataset[datasetKeys[field]];
                updateOutput(field);
            });

            document.querySelector('#selected-vehicle-image').src = radio.dataset.image;
            document.querySelector('#selected-vehicle-name').textContent = radio.dataset.name;
            document.querySelector('#selection-mode').textContent = 'النمط المختار';
            applyingPreset = false;
        });
    });

    window.addEventListener('pageshow', () => {
        fields.forEach(updateOutput);
    });

    form.addEventListener('submit', () => {
        const button = document.querySelector('#submit-button');
        button.disabled = true;
        button.querySelector('span').textContent = 'جارٍ تحليل المواصفات...';
    });
}
