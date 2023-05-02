require('dotenv').config();

const { writeFileSync, readdirSync, unlinkSync } = require('fs');
const { resolve, join } = require('path');
const axios = require('axios');

const [countryName, productName] = process.argv.slice(2);

const encoding = 'utf8';
const API_URL = process.env.API_URL || 'https://api.hestia.earth';
const ROOT = resolve(join(__dirname, '../'));
const fixturesFolder = join(ROOT, 'tests', 'fixtures', 'integration');

const searchCycles = async () => {
  const query = {
    bool: {
      must: [
        { match: { '@type': 'Cycle' } },
        {
          nested: {
            path: 'products',
            query: {
              bool: {
                must: [
                  { match: { 'products.term.name.keyword': productName } },
                  { match: { 'products.primary': true } }
                ]
              }
            }
          }
        },
        { match: { 'site.country.name.keyword': countryName } }
      ],
      must_not: [
        { match: { aggregated: true } }
      ]
    }
  };
  const { data: { results } } = await axios.post(`${API_URL}/search`, {
    limit: 1000,
    fields: ['@id'],
    query
  });
  return results;
};

const listExistingCycles = () =>
  readdirSync(join(fixturesFolder, 'cycles'))
    .filter(filename => filename.endsWith('.jsonld'))
    .map(filename => filename.split('.')[0])

const getData = async (url) => {
  const {
    data: { '@context': contextUrl, defaultSource, source, emissions, measurements, practices, originalId, ...data }
  } = await axios.get(url);
  return { ...data, dataPrivate: true };
};

const downloadCycle = async (cycleId) => {
  const filepath = join(fixturesFolder, 'cycles', `${cycleId}.jsonld`);
  try {
    const cycle = await getData(`${API_URL}/cycles/${cycleId}`);
    // make sure primary product has a value
    if (!cycle.products?.find(p => p.primary)?.value?.length) {
      throw Error('Cycle product has no value');
    }
    cycle.site.country = (await getData(`${API_URL}/sites/${cycle.site['@id']}`)).country;
    writeFileSync(filepath, JSON.stringify(cycle, null, 2), encoding);
  }
  catch (err) {
    console.error('Could not download Cycle or Site, skipping', cycleId, err);
    try { unlinkSync(filepath) }
    catch (err1) {}
  }
};

const run = async () => {
  const cycleIds = countryName && productName
    ? (await searchCycles()).map(cycle => cycle['@id'])
    : listExistingCycles();

  console.log('Found', cycleIds.length, 'cycles for', productName, 'in', countryName);
  return Promise.all(cycleIds.map(downloadCycle));
};

run().then(() => process.exit(0)).catch(err => {
  console.error(err);
  process.exit(1);
});
