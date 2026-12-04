/* Run on an NAS archive page in your normal browser. Reads the 170 public
 * attachment URLs pinned below; saves original bytes as a local JSON download.
 * Does not read forms, passwords or cookie values, upload files, or execute HTML.
 * Requests use the normal same-origin browser session, 1.5 seconds apart.
 * Stops on access/verification responses; never retries or solves challenges.
 */
(async () => {
  if (location.origin !== "https://www.nas.gov.sg") throw new Error("Run this on the NAS website.");
  if (window.nasHtmlExport?.running) throw new Error("An export is already running.");
  const sources = [
  {
    "record_id": "7911cb26-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2005040401.htm"
  },
  {
    "record_id": "7a80add8-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2005060202.htm"
  },
  {
    "record_id": "7ed8972c-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2007090401.htm"
  },
  {
    "record_id": "74cc43de-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/1997112503.htm"
  },
  {
    "record_id": "7daf8b9e-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2005091602.htm"
  },
  {
    "record_id": "74471a63-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/1997100410.htm"
  },
  {
    "record_id": "7468afba-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/1997102303.htm"
  },
  {
    "record_id": "74c17dda-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/1998102907.htm"
  },
  {
    "record_id": "74cdbb58-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/1998020702.htm"
  },
  {
    "record_id": "74dcdff1-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/1998120104.htm"
  },
  {
    "record_id": "74df0e0a-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/1998090103.htm"
  },
  {
    "record_id": "7503b8dd-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/1998062802.htm"
  },
  {
    "record_id": "75210746-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/19970815-3.htm"
  },
  {
    "record_id": "752847c5-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/1998091702.htm"
  },
  {
    "record_id": "752f685a-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/1998092004.htm"
  },
  {
    "record_id": "75329562-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/1998102307.htm"
  },
  {
    "record_id": "754a9a79-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/1998081512.htm"
  },
  {
    "record_id": "754dc3d1-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2000120705.htm"
  },
  {
    "record_id": "7550484a-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2000081305.htm"
  },
  {
    "record_id": "755c466d-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/1999032608.htm"
  },
  {
    "record_id": "7565f142-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/1999092904.htm"
  },
  {
    "record_id": "75671c45-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2000033106.htm"
  },
  {
    "record_id": "756fb3a5-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2000081603.htm"
  },
  {
    "record_id": "75711696-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2000041105.htm"
  },
  {
    "record_id": "75728c81-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2000091606.htm"
  },
  {
    "record_id": "7572a364-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2000091607.htm"
  },
  {
    "record_id": "757bdf15-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2001060804.htm"
  },
  {
    "record_id": "75844fbd-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/1999100706.htm"
  },
  {
    "record_id": "7589f17c-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/1999090603.htm"
  },
  {
    "record_id": "7591bc2f-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2001060408.htm"
  },
  {
    "record_id": "75965c30-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2000082608.htm"
  },
  {
    "record_id": "75999797-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2000061402.htm"
  },
  {
    "record_id": "759ac688-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2000111505.htm"
  },
  {
    "record_id": "75a29319-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/1999060604.htm"
  },
  {
    "record_id": "75a69296-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/1999022005.htm"
  },
  {
    "record_id": "75b27883-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2000030909.htm"
  },
  {
    "record_id": "75c96033-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2000063010.htm"
  },
  {
    "record_id": "75c9a28f-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2000112004.htm"
  },
  {
    "record_id": "75cbaf8a-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2001020604.htm"
  },
  {
    "record_id": "75ce7c7b-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/1999091804.htm"
  },
  {
    "record_id": "75d0c182-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/1999102502.htm"
  },
  {
    "record_id": "75d3bb41-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/1999081404.htm"
  },
  {
    "record_id": "75d4dfc2-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2000012801.htm"
  },
  {
    "record_id": "75dbd969-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2000021005.htm"
  },
  {
    "record_id": "75de8a0f-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2000080704.htm"
  },
  {
    "record_id": "75e2159c-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2000090607.htm"
  },
  {
    "record_id": "75e52e5b-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2000102306.htm"
  },
  {
    "record_id": "75f0aff4-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/1997062402.htm"
  },
  {
    "record_id": "75f47cff-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2002081606.htm"
  },
  {
    "record_id": "76030e30-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2001101504.htm"
  },
  {
    "record_id": "760dc1d2-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/1998112803.htm"
  },
  {
    "record_id": "761daa05-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2001022604.htm"
  },
  {
    "record_id": "761f0c43-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2001090604.htm"
  },
  {
    "record_id": "76389b45-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/1997021001.htm"
  },
  {
    "record_id": "763d2db0-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2001111204.htm"
  },
  {
    "record_id": "764a3c29-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2002060706.htm"
  },
  {
    "record_id": "764e85c3-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2001080404.htm"
  },
  {
    "record_id": "765172f4-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2001091908.htm"
  },
  {
    "record_id": "7656c032-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2002020501.htm"
  },
  {
    "record_id": "765ff50f-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2002021703.htm"
  },
  {
    "record_id": "7660aa90-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/1996112606.htm"
  },
  {
    "record_id": "76661482-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2001112103.htm"
  },
  {
    "record_id": "766b652e-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2002091504.htm"
  },
  {
    "record_id": "76701950-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/1997051610.htm"
  },
  {
    "record_id": "7675faa2-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2001081706.htm"
  },
  {
    "record_id": "76846b60-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2001052211.htm"
  },
  {
    "record_id": "7686bcf8-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2000010306.htm"
  },
  {
    "record_id": "7686d766-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2001030204.htm"
  },
  {
    "record_id": "7687e471-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/19970921.htm"
  },
  {
    "record_id": "769aa3ca-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/1999041702.htm"
  },
  {
    "record_id": "76a1949e-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2003060402.htm"
  },
  {
    "record_id": "76a57fca-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2003020703.htm"
  },
  {
    "record_id": "76b9bd18-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2003081507.htm"
  },
  {
    "record_id": "76bf1b8d-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/1999100705.htm"
  },
  {
    "record_id": "76d608e8-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2003021806.htm"
  },
  {
    "record_id": "76dda8b2-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2003121603.htm"
  },
  {
    "record_id": "76e48686-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/1998010702.htm"
  },
  {
    "record_id": "76ebf990-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2000060202.htm"
  },
  {
    "record_id": "771eeb7a-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2000030105.htm"
  },
  {
    "record_id": "7750583f-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2003090608.htm"
  },
  {
    "record_id": "776a522e-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/19970826-9.htm"
  },
  {
    "record_id": "77864fa5-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2003091603.htm"
  },
  {
    "record_id": "77874728-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2004013004.htm"
  },
  {
    "record_id": "778fb346-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2003053004.htm"
  },
  {
    "record_id": "7793da9d-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/1997062704.htm"
  },
  {
    "record_id": "7794faf9-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/1996100801.htm"
  },
  {
    "record_id": "779f1f8f-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/19970912-2.htm"
  },
  {
    "record_id": "77ad7202-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2004010803.htm"
  },
  {
    "record_id": "77c290bc-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2001040709.htm"
  },
  {
    "record_id": "77cfc611-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2003092702.htm"
  },
  {
    "record_id": "781e0532-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/1999070605.htm"
  },
  {
    "record_id": "783b4d4c-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2005021701.htm"
  },
  {
    "record_id": "783ce38c-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/1999073001.htm"
  },
  {
    "record_id": "784ae26c-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2004061002.htm"
  },
  {
    "record_id": "7862f038-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2002053105.htm"
  },
  {
    "record_id": "7864f24a-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2003072308.htm"
  },
  {
    "record_id": "7867ae45-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2000030106.htm"
  },
  {
    "record_id": "786f2253-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2004022201.htm"
  },
  {
    "record_id": "787158da-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2004082002.htm"
  },
  {
    "record_id": "7875a809-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2004062302.htm"
  },
  {
    "record_id": "7882c8c1-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2004042102.htm"
  },
  {
    "record_id": "7892fcca-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/1999112503.htm"
  },
  {
    "record_id": "7893f241-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2000021502.htm"
  },
  {
    "record_id": "78acaa9c-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2005042302.htm"
  },
  {
    "record_id": "78e3ae21-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2005032202.htm"
  },
  {
    "record_id": "78fcf831-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2004112501.htm"
  },
  {
    "record_id": "791aae1a-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2004110702.htm"
  },
  {
    "record_id": "79d487bc-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2005051701.htm"
  },
  {
    "record_id": "7c86527d-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2005062404.htm"
  },
  {
    "record_id": "7c93b20f-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2005070301.htm"
  },
  {
    "record_id": "7d0aeec6-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2006031303.htm"
  },
  {
    "record_id": "7d41ac64-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2005071101.htm"
  },
  {
    "record_id": "7d41c1b1-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2005072601.htm"
  },
  {
    "record_id": "7d41d841-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2005080804.htm"
  },
  {
    "record_id": "7d424d34-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2005081201.htm"
  },
  {
    "record_id": "7d764d46-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2005072203.htm"
  },
  {
    "record_id": "7d8e9a77-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/20060225995.htm"
  },
  {
    "record_id": "7d90d2ab-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2005112101.htm"
  },
  {
    "record_id": "7dadbb1f-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2005091402.htm"
  },
  {
    "record_id": "7dadd091-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2005091301.htm"
  },
  {
    "record_id": "7db400ce-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2005100302.htm"
  },
  {
    "record_id": "7db9174d-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2006040601.htm"
  },
  {
    "record_id": "7dbeca53-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2006021001.htm"
  },
  {
    "record_id": "7dbfe4e1-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2006071102.htm"
  },
  {
    "record_id": "7ddc5838-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/20070328977.htm"
  },
  {
    "record_id": "7df78cd4-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2006041102.htm"
  },
  {
    "record_id": "7df7cf2b-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2006041601.htm"
  },
  {
    "record_id": "7e21d285-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2006032001.htm"
  },
  {
    "record_id": "7e3434d6-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2006022402.htm"
  },
  {
    "record_id": "7e4f10d8-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2006061302.htm"
  },
  {
    "record_id": "7e5473e2-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/20060422994.htm"
  },
  {
    "record_id": "7e729892-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/20070707993.htm"
  },
  {
    "record_id": "7e8e4f2b-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/20060818976.htm"
  },
  {
    "record_id": "7eb0900f-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/20070223987.htm"
  },
  {
    "record_id": "7eb69f39-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/20060701991.htm"
  },
  {
    "record_id": "7eb9a264-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/2006051901.htm"
  },
  {
    "record_id": "7ebfb5e3-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/20060703988.htm"
  },
  {
    "record_id": "7ef3b31c-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/20070619989.htm"
  },
  {
    "record_id": "7f016c84-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/20070925981.htm"
  },
  {
    "record_id": "7f0fe3fc-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/20080215994.htm"
  },
  {
    "record_id": "7f116be5-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/20071014997.htm"
  },
  {
    "record_id": "7f5e4e22-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/20071002986.htm"
  },
  {
    "record_id": "7f5f4b8c-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/20070811995.htm"
  },
  {
    "record_id": "7f71fab7-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/20070714995.htm"
  },
  {
    "record_id": "7f7b81d8-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/20070817985.htm"
  },
  {
    "record_id": "7f8c8356-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/20080429980.htm"
  },
  {
    "record_id": "7f93c20a-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/20080211985.htm"
  },
  {
    "record_id": "7fa63bde-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/20070703990.htm"
  },
  {
    "record_id": "7fa88526-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/20080813988.htm"
  },
  {
    "record_id": "7fff30cc-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/20090316002.htm"
  },
  {
    "record_id": "800628c9-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/20090216001.htm"
  },
  {
    "record_id": "80066eb7-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/20081117003.htm"
  },
  {
    "record_id": "80069dfa-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/20081128002.htm"
  },
  {
    "record_id": "800f3409-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/20090416001.htm"
  },
  {
    "record_id": "800fa808-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/20090420001.htm"
  },
  {
    "record_id": "805400c0-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/20090821003.htm"
  },
  {
    "record_id": "80731b8b-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/20091105001.htm"
  },
  {
    "record_id": "80780135-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/20091116001.htm"
  },
  {
    "record_id": "80861d71-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/20091221001.htm"
  },
  {
    "record_id": "8088cce2-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/20100104007.htm"
  },
  {
    "record_id": "80979d08-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/20100226001.htm"
  },
  {
    "record_id": "80ac71c8-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/20100427001.htm"
  },
  {
    "record_id": "80b9775d-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/20100530002.htm"
  },
  {
    "record_id": "80cd53ab-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/20100712001.htm"
  },
  {
    "record_id": "80dc164e-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/20100823001.htm"
  },
  {
    "record_id": "80fb5b18-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/20101123001.htm"
  },
  {
    "record_id": "810d49df-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/20110127002.htm"
  },
  {
    "record_id": "810d6b91-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/20110127003.htm"
  },
  {
    "record_id": "811c4c79-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/20110329002.htm"
  },
  {
    "record_id": "812b9ff3-115d-11e3-83d5-0050568939ad",
    "url": "https://www.nas.gov.sg/archivesonline/data/pdfdoc/20110518003.htm"
  }
];
  const catalogueHash = "79fb4efb7d43a7f5e4b47c5a7410269e1e4be16e19d3085404ab26ccecf1b87c";
  const answer = window.prompt("Start from which source? Use 1 for the first run; a later number resumes.", "1");
  if (answer === null) return;
  const start = Number(answer);
  if (!Number.isInteger(start) || start < 1 || start > sources.length) throw new Error("Invalid source number.");
  const controller = new AbortController();
  window.nasHtmlExport = {running: true, cancel: () => controller.abort()};
  const result = {schema_version: 1, catalogue_sha256: catalogueHash,
    requested_start_source: start, total_sources: sources.length,
    started_at: new Date().toISOString(), completed: false, stop_reason: null, records: []};
  try {
    for (let index = start - 1; index < sources.length; index++) {
      if (controller.signal.aborted) throw new Error("Cancelled by user.");
      const source = sources[index];
      const url = new URL(source.url);
      if (url.origin !== location.origin || !url.pathname.startsWith("/archivesonline/data/pdfdoc/")) {
        throw new Error("Unexpected source URL; stopping.");
      }
      await new Promise((resolve) => setTimeout(resolve, 1500));
      const response = await fetch(url, {credentials: "same-origin", signal: controller.signal});
      const action = response.headers.get("x-amzn-waf-action");
      if ([202, 401, 403, 429, 503].includes(response.status) || ["challenge", "captcha"].includes(action)) {
        throw new Error(`Access/verification response at source ${index + 1}; stopped without retries.`);
      }
      if (response.status !== 200 || new URL(response.url).origin !== location.origin) {
        throw new Error(`Unexpected HTTP response at source ${index + 1}; stopped without retries.`);
      }
      const bytes = new Uint8Array(await response.arrayBuffer());
      if (!bytes.length || bytes.length > 20000000) throw new Error("Empty or oversized source; stopping.");
      let binary = "";
      for (let offset = 0; offset < bytes.length; offset += 32768) {
        binary += String.fromCharCode(...bytes.subarray(offset, offset + 32768));
      }
      result.records.push({...source, body_base64: btoa(binary)});
      console.log(`NAS HTML: ${index + 1}/${sources.length} sources.`);
    }
    result.completed = true;
  } catch (error) {
    result.stop_reason = String(error.message || error);
    console.warn(result.stop_reason);
  } finally {
    window.nasHtmlExport.running = false;
    result.finished_at = new Date().toISOString();
    const objectUrl = URL.createObjectURL(new Blob([JSON.stringify(result, null, 2)], {type: "application/json"}));
    const download = document.createElement("a");
    download.href = objectUrl;
    download.download = start > 1 ? `nas-html-sources-from-${start}.json` : "nas-html-sources.json";
    download.click();
    setTimeout(() => URL.revokeObjectURL(objectUrl), 10000);
    console.log(`Saved ${result.records.length} sources; complete: ${result.completed}.`, result.stop_reason || "");
  }
})();
