const { directusFetch, downloadImg } = require('../lib/directus');

const SITE_ID = process.env.SITE_ID || 'broklands';

module.exports = async function () {
  try {
    const { data: services } = await directusFetch(
      `/items/services?sort=sort&filter[site_id][_eq]=${SITE_ID}&fields=*,subservices.slug,subservices.title,subservices.description,price_rows.name,price_rows.price,price_rows.sort,faq_items.question,faq_items.answer,faq_items.sort,content_blocks.heading,content_blocks.text,content_blocks.sort`
    );

    const all = await Promise.all(services.map(async s => ({
      slug:       (s.slug || '').trim(),
      title:      (s.title || '').trim(),
      desc:       s.description || '',
      descShort:  (s.description || '').split(/[.!?]/)[0].trim(),
      isOnlySub:  (s.subservices || []).length === 1,
      onlySubSlug:(s.subservices || []).length === 1 ? ((s.subservices[0] && s.subservices[0].slug) || '').trim() : '',
      img:        await downloadImg(s.hero_image,        '/images/hero-1.jpg', 'width=1920&quality=85'),
      imgMobile:  await downloadImg(s.hero_image_mobile, '', 'width=768&quality=80') || await downloadImg(s.hero_image, '/images/hero-1.jpg', 'width=768&quality=80'),
      tableTitle: s.table_title || '',
      subservices: (s.subservices || []).map(sub => ({
        name: (sub.title || '').trim(),
        slug: (sub.slug || '').trim(),
        desc: sub.description || '',
      })),
      rows: (s.price_rows || [])
        .sort((a, b) => (a.sort || 0) - (b.sort || 0))
        .map(r => ({ name: r.name || '', price: r.price || '' })),
      faq: (s.faq_items || [])
        .sort((a, b) => (a.sort || 0) - (b.sort || 0))
        .map(f => ({ q: f.question || '', a: f.answer || '' })),
      descBlocks: (s.content_blocks || [])
        .sort((a, b) => (a.sort || 0) - (b.sort || 0))
        .map(b => ({ h2: b.heading || '', text: b.text || '' })),
    })));

    return all;
  } catch (err) {
    console.error('[parent_services_multi.js] Directus fetch failed:', err.message);
    return [];
  }
};
