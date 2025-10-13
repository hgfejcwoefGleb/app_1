ymaps.ready(init);
function init(){
    let myMap = new ymaps.Map("map", {
                center: [56.325893, 44.004109],
                zoom: 12
            }, {
            searchControlProvider: 'yandex#search'
            });

let req = new XMLHttpRequest();

req.onreadystatechange = function () {
    if (this.readyState == 4 && this.status == 200) {
        let companies = JSON.parse(this.responseText);

        for (const company of Object.values(companies)) {
        let iconUrl = getCompanyIcon(company);
        if (!company.coords || company.coords.length !== 2) {
                    console.warn(`Пропускаем компанию без координат: ${company.name}`);
                    return;
                }

        const address = [company.ADDRESS?.PROVINCE, company.ADDRESS?.ADDRESS_1]
            .filter(part => part && part.trim())
            .join(', ') || 'Адрес не указан';
            myMap.geoObjects.add(
                new ymaps.Placemark(
                    company['coords'],
                    {
                        balloonContent: `
                            <strong>${company.TITLE}</strong>\n
                            ${address}
                        `
                    },
                    {
                            iconLayout: 'default#image',
                            iconImageHref: iconUrl,
                            iconImageSize: [40, 40],
                            iconImageOffset: [-16, -16],
                            hideIconOnBalloonOpen: false,
                            balloonOffset: [0, -40]
                        }
                )
            );
        }
    }
};

req.open("GET", "/map/get_companies/");
req.send();
}

function getCompanyIcon(company) {
    switch(company.TITLE || 'default') {
        case 'НИУ ВШЭ НН':
            return '/static/images/hse nn logo.png';
        case 'Офис':
            return '/static/images/office.png';
        case 'Адвокат':
            return '/static/images/lawyer.png';
        default:
            return '/static/images/default.png';
    }
    }