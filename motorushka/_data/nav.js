const { directusFetch } = require('../lib/directus');

const SITE_ID = process.env.SITE_ID || 'broklands';

module.exports = async function () {
  try {
    const { data: services } = await directusFetch(
      `/items/services?sort=sort&filter[site_id][_eq]=${SITE_ID}&fields=slug,title,subservices.slug,subservices.title`
    );

    return {
      services: services.map(s => {
        const subs = (s.subservices || []).map(sub => ({
          name: (sub.title || '').trim(),
          slug: (sub.slug || '').trim(),
        }));
        const slug = (s.slug || '').trim();
        return {
          name: (s.title || '').trim(),
          slug,
          directSlug: slug,
          subservices: subs,
        };
      }),
      company: [
        { name: 'Наши работы', slug: 'nashi-raboty' },
        { name: 'Контакты',    slug: 'kontakty' },
      ],
    };
  } catch (err) {
    console.error('[nav.js] Directus fetch failed:', err.message);
    return { services: [], company: [
      { name: 'Наши работы', slug: 'nashi-raboty' },
      { name: 'Контакты',    slug: 'kontakty' },
    ]};
  }
};
