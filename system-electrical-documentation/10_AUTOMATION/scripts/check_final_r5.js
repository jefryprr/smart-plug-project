const s = '90a30bd9db32d579';
const info = await eda.dmt_Schematic.getSchematicInfo(s);
return {name: info && info.name, pages: info && info.page.map(x => x.name), all: (await eda.dmt_Schematic.getAllSchematicsInfo()).map(x => ({name: x.name, uuid: x.uuid, pages: x.page.length}))};
