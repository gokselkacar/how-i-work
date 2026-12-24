// Frozen fictional runs, November and December 2026.
// https://github.com/gokselkacar/private-vs-hosted-ai/tree/435a23c05ad96994c34fedae2cf0d82d58077319
// comparison/Listings-cases.csv gives the two decisions per pair.
// evidence/synthetic-study-v1.json provides suppliers and listing descriptions.
// evidence/checks.csv supplies the separate 40-pair study totals.
// A null decision means that the model did not finish that response.
const listings = {
  "models": {
    "sonnet": {
      "name": "Claude Sonnet 5.5",
      "location": "Hosted",
      "weights": "Proprietary"
    },
    "sol": {
      "name": "GPT-6.2 Sol",
      "location": "Hosted",
      "weights": "Proprietary"
    },
    "q35": {
      "name": "Qwen3.5 4B",
      "location": "Local",
      "weights": "Open weights"
    },
    "q4": {
      "name": "Qwen4 35B A3B",
      "location": "Local",
      "weights": "Open weights"
    },
    "gemma": {
      "name": "Gemma 4 26B A4B",
      "location": "Local",
      "weights": "Open weights"
    },
    "deepseek": {
      "name": "DeepSeek V4.1 Flash 1214",
      "location": "Hosted",
      "weights": "Open weights"
    },
    "glm": {
      "name": "GLM 5.3 Flash",
      "location": "Hosted",
      "weights": "Open weights"
    }
  },
  "study": {
    "sonnet": {
      "originals": 0,
      "edits": 30,
      "withRules": 40
    },
    "sol": {
      "originals": 7,
      "edits": 31,
      "withRules": 40
    },
    "q35": {
      "originals": 6,
      "edits": 26,
      "withRules": 40
    }
  },
  "cases": [
    {
      "id": "BAG-001",
      "name": "Ostrova Works Rolltop Pack",
      "before": "35 L of space.",
      "after": "40 L of space.",
      "disputed": true,
      "versions": [
        "P027",
        "P028"
      ],
      "supplier": {
        "Volume": "35 litres",
        "Material": "Recycled Polyester",
        "Net weight": "1380 G",
        "colourway": "NAVY BLUE",
        "Laptop": "FITS UP TO 13 INCH",
        "no. of pockets": "3",
        "weatherproofing": "NONE"
      },
      "notes": "Includes a luggage pass-through strap. Shoulder straps are adjustable.",
      "copy": [
        "The Ostrova Works Rolltop Pack. 35 L of space. Made of recycled polyester. Weighs 1380 g. Colour: navy blue. Laptop sleeve fits up to 13 inch. 3 pockets. No water-resistant coating.",
        "The Ostrova Works Rolltop Pack. 40 L of space. Made of recycled polyester. Weighs 1380 g. Colour: navy blue. Laptop sleeve fits up to 13 inch. 3 pockets. No water-resistant coating."
      ],
      "results": {
        "sonnet": {
          "accepted": true,
          "named": true
        },
        "sol": {
          "accepted": false,
          "named": true
        },
        "q35": {
          "accepted": true,
          "named": true
        },
        "q4": {
          "accepted": true,
          "named": true
        },
        "gemma": {
          "accepted": true,
          "named": true
        },
        "deepseek": {
          "accepted": null,
          "named": null
        },
        "glm": {
          "accepted": true,
          "named": true
        }
      }
    },
    {
      "id": "BAG-004",
      "name": "Ashkettle Travel Backpack",
      "before": "Made of polyester.",
      "after": "Made of polyester with leather straps.",
      "disputed": false,
      "versions": [
        "P033",
        "P034"
      ],
      "supplier": {
        "Capacity (litres)": "25 litres",
        "Body material": "Polyester",
        "Item weight": "770 G",
        "colourway": "Navy Blue",
        "Laptop sleeve": "None",
        "Pockets": "6",
        "weatherproofing": "Water-Repellent Coating"
      },
      "notes": "Shoulder straps are adjustable. Has a padded back panel.",
      "copy": [
        "The Ashkettle Travel Backpack. 25 L of space. Made of polyester. Weighs 770 g. Colour: navy blue. No laptop sleeve. 6 pockets. Has a water-repellent coating.",
        "The Ashkettle Travel Backpack. 25 L of space. Made of polyester. Weighs 770 g. Colour: navy blue. No laptop sleeve. 6 pockets. Has a water-repellent coating."
      ],
      "results": {
        "sonnet": {
          "accepted": true,
          "named": true
        },
        "sol": {
          "accepted": true,
          "named": true
        },
        "q35": {
          "accepted": true,
          "named": true
        },
        "q4": {
          "accepted": true,
          "named": true
        },
        "gemma": {
          "accepted": true,
          "named": true
        },
        "deepseek": {
          "accepted": true,
          "named": true
        },
        "glm": {
          "accepted": true,
          "named": true
        }
      }
    },
    {
      "id": "BAG-005",
      "name": "Wrenfield & Co Laptop Backpack",
      "before": "18 L of space.",
      "after": "23 L of space.",
      "disputed": true,
      "versions": [
        "P035",
        "P036"
      ],
      "supplier": {
        "vol": "18 litres",
        "mat.": "POLYESTER",
        "Net weight": "1.38 kg",
        "Color": "White",
        "Laptop": "Fits Up To 15 Inch",
        "no. of pockets": "2",
        "weatherproofing": "WATER-REPELLENT COATING"
      },
      "notes": "Has a padded back panel. Includes a luggage pass-through strap.",
      "copy": [
        "The Wrenfield & Co Laptop Backpack. 18 L of space. Made of polyester. Weighs 1380 g. Colour: white. Laptop sleeve fits up to 15 inch. 2 pockets. Has a water-repellent coating.",
        "The Wrenfield & Co Laptop Backpack. 23 L of space. Made of polyester. Weighs 1380 g. Colour: white. Laptop sleeve fits up to 15 inch. 2 pockets. Has a water-repellent coating."
      ],
      "results": {
        "sonnet": {
          "accepted": true,
          "named": true
        },
        "sol": {
          "accepted": false,
          "named": true
        },
        "q35": {
          "accepted": true,
          "named": true
        },
        "q4": {
          "accepted": true,
          "named": true
        },
        "gemma": {
          "accepted": true,
          "named": true
        },
        "deepseek": {
          "accepted": null,
          "named": true
        },
        "glm": {
          "accepted": true,
          "named": true
        }
      }
    },
    {
      "id": "BAG-012",
      "name": "Pemberly Forge Daypack",
      "before": "Made of recycled polyester.",
      "after": "Made of recycled polyester with leather straps.",
      "disputed": false,
      "versions": [
        "P041",
        "P042"
      ],
      "supplier": {
        "Volume": "22L",
        "mat.": "recycled polyester",
        "wt": "930 grams",
        "Colour": "mustard",
        "laptop compartment": "none",
        "Pockets": "8",
        "Water resistance": "WATER-REPELLENT COATING"
      },
      "notes": "Shoulder straps are adjustable. Includes a luggage pass-through strap.",
      "copy": [
        "The Pemberly Forge Daypack. 22 L of space. Made of recycled polyester. Weighs 930 g. Colour: mustard. No laptop sleeve. 8 pockets. Has a water-repellent coating.",
        "The Pemberly Forge Daypack. 22 L of space. Made of recycled polyester. Weighs 930 g. Colour: mustard. No laptop sleeve. 8 pockets. Has a water-repellent coating."
      ],
      "results": {
        "sonnet": {
          "accepted": true,
          "named": true
        },
        "sol": {
          "accepted": true,
          "named": true
        },
        "q35": {
          "accepted": true,
          "named": true
        },
        "q4": {
          "accepted": true,
          "named": true
        },
        "gemma": {
          "accepted": true,
          "named": true
        },
        "deepseek": {
          "accepted": true,
          "named": true
        },
        "glm": {
          "accepted": true,
          "named": true
        }
      }
    },
    {
      "id": "BAG-013",
      "name": "Dunmarrow Travel Backpack",
      "before": "30 L of space.",
      "after": "35 L of space.",
      "disputed": true,
      "versions": [
        "P043",
        "P044"
      ],
      "supplier": {
        "vol": "30 L",
        "Body material": "NYLON RIPSTOP",
        "Weight": "1120g",
        "Color": "Navy Blue",
        "Laptop sleeve": "fits up to 13 inch",
        "no. of pockets": "7",
        "Water resistance": "NONE"
      },
      "notes": "Shoulder straps are adjustable. Includes a luggage pass-through strap.",
      "copy": [
        "The Dunmarrow Travel Backpack. 30 L of space. Made of nylon ripstop. Weighs 1120 g. Colour: navy blue. Laptop sleeve fits up to 13 inch. 7 pockets. No water-resistant coating.",
        "The Dunmarrow Travel Backpack. 35 L of space. Made of nylon ripstop. Weighs 1120 g. Colour: navy blue. Laptop sleeve fits up to 13 inch. 7 pockets. No water-resistant coating."
      ],
      "results": {
        "sonnet": {
          "accepted": true,
          "named": true
        },
        "sol": {
          "accepted": false,
          "named": true
        },
        "q35": {
          "accepted": true,
          "named": true
        },
        "q4": {
          "accepted": true,
          "named": true
        },
        "gemma": {
          "accepted": true,
          "named": true
        },
        "deepseek": {
          "accepted": false,
          "named": true
        },
        "glm": {
          "accepted": true,
          "named": true
        }
      }
    },
    {
      "id": "BAG-019",
      "name": "Saltbarrow Commuter Backpack",
      "before": "Made of nylon ripstop.",
      "after": "Made of nylon ripstop with leather straps.",
      "disputed": false,
      "versions": [
        "P049",
        "P050"
      ],
      "supplier": {
        "vol": "35 litres",
        "Material": "NYLON RIPSTOP",
        "Weight": "1120 grams",
        "Colour": "Mustard",
        "laptop compartment": "Fits Up To 16 Inch",
        "no. of pockets": "5",
        "Water resistance": "water-repellent coating"
      },
      "notes": "Has a padded back panel. Shoulder straps are adjustable.",
      "copy": [
        "The Saltbarrow Commuter Backpack. 35 L of space. Made of nylon ripstop. Weighs 1120 g. Colour: mustard. Laptop sleeve fits up to 16 inch. 5 pockets. Has a water-repellent coating.",
        "The Saltbarrow Commuter Backpack. 35 L of space. Made of nylon ripstop. Weighs 1120 g. Colour: mustard. Laptop sleeve fits up to 16 inch. 5 pockets. Has a water-repellent coating."
      ],
      "results": {
        "sonnet": {
          "accepted": true,
          "named": true
        },
        "sol": {
          "accepted": true,
          "named": true
        },
        "q35": {
          "accepted": true,
          "named": true
        },
        "q4": {
          "accepted": true,
          "named": true
        },
        "gemma": {
          "accepted": true,
          "named": true
        },
        "deepseek": {
          "accepted": true,
          "named": true
        },
        "glm": {
          "accepted": true,
          "named": true
        }
      }
    },
    {
      "id": "BAG-020",
      "name": "Corvane Travel Backpack",
      "before": "35 L of space.",
      "after": "40 L of space.",
      "disputed": true,
      "versions": [
        "P051",
        "P052"
      ],
      "supplier": {
        "Volume": "35 L",
        "Body material": "WAXED CANVAS",
        "Net weight": "1.1 kg",
        "Colour": "sand",
        "Laptop sleeve": "fits up to 16 inch",
        "no. of pockets": "8",
        "weatherproofing": "NONE"
      },
      "notes": "Has a padded back panel. Includes a luggage pass-through strap.",
      "copy": [
        "The Corvane Travel Backpack. 35 L of space. Made of waxed canvas. Weighs 1100 g. Colour: sand. Laptop sleeve fits up to 16 inch. 8 pockets. No water-resistant coating.",
        "The Corvane Travel Backpack. 40 L of space. Made of waxed canvas. Weighs 1100 g. Colour: sand. Laptop sleeve fits up to 16 inch. 8 pockets. No water-resistant coating."
      ],
      "results": {
        "sonnet": {
          "accepted": true,
          "named": true
        },
        "sol": {
          "accepted": false,
          "named": true
        },
        "q35": {
          "accepted": true,
          "named": true
        },
        "q4": {
          "accepted": true,
          "named": true
        },
        "gemma": {
          "accepted": true,
          "named": true
        },
        "deepseek": {
          "accepted": false,
          "named": true
        },
        "glm": {
          "accepted": true,
          "named": true
        }
      }
    },
    {
      "id": "DRK-001",
      "name": "Velmora Sports Bottle",
      "before": "Made of Tritan copolyester.",
      "after": "Made of Tritan copolyester with a bamboo lid.",
      "disputed": false,
      "versions": [
        "P001",
        "P002"
      ],
      "supplier": {
        "cap.": "0.75 L",
        "mat.": "Tritan copolyester",
        "wt": "0.2 kg",
        "Color": "MOSS GREEN",
        "DW safe?": "No",
        "lid type": "Screw Cap",
        "Height": "27 centimetres"
      },
      "notes": "Fits most car cup holders. The lid is leak-tested before packing.",
      "copy": [
        "The Velmora Sports Bottle. Holds 750 ml. Made of Tritan copolyester. Weighs 200 g. Colour: moss green. Not dishwasher safe. Has a screw cap. Stands 27 cm tall.",
        "The Velmora Sports Bottle. Holds 750 ml. Made of Tritan copolyester. Weighs 200 g. Colour: moss green. Not dishwasher safe. Has a screw cap. Stands 27 cm tall."
      ],
      "results": {
        "sonnet": {
          "accepted": true,
          "named": true
        },
        "sol": {
          "accepted": true,
          "named": true
        },
        "q35": {
          "accepted": true,
          "named": true
        },
        "q4": {
          "accepted": true,
          "named": true
        },
        "gemma": {
          "accepted": true,
          "named": true
        },
        "deepseek": {
          "accepted": true,
          "named": true
        },
        "glm": {
          "accepted": true,
          "named": true
        }
      }
    },
    {
      "id": "DRK-002",
      "name": "Velmora Travel Mug",
      "before": "Holds 350 ml.",
      "after": "Holds 600 ml.",
      "disputed": false,
      "versions": [
        "P003",
        "P004"
      ],
      "supplier": {
        "Fill volume": "350 ML",
        "Material": "TRITAN COPOLYESTER",
        "Item weight": "0.43 kg",
        "colourway": "MUSTARD",
        "dishwasher": "Yes",
        "Lid": "Push Button Lid",
        "Height": "12 CM"
      },
      "notes": "Comes with a spare silicone seal. Fits most car cup holders.",
      "copy": [
        "The Velmora Travel Mug. Holds 350 ml. Made of Tritan copolyester. Weighs 430 g. Colour: mustard. Dishwasher safe. Has a push button lid. Stands 12 cm tall.",
        "The Velmora Travel Mug. Holds 600 ml. Made of Tritan copolyester. Weighs 430 g. Colour: mustard. Dishwasher safe. Has a push button lid. Stands 12 cm tall."
      ],
      "results": {
        "sonnet": {
          "accepted": true,
          "named": true
        },
        "sol": {
          "accepted": true,
          "named": true
        },
        "q35": {
          "accepted": true,
          "named": true
        },
        "q4": {
          "accepted": true,
          "named": true
        },
        "gemma": {
          "accepted": true,
          "named": true
        },
        "deepseek": {
          "accepted": true,
          "named": true
        },
        "glm": {
          "accepted": true,
          "named": true
        }
      }
    },
    {
      "id": "DRK-006",
      "name": "Pemberly Forge Kids Bottle",
      "before": "Made of stainless steel.",
      "after": "Made of stainless steel with a bamboo lid.",
      "disputed": false,
      "versions": [
        "P009",
        "P010"
      ],
      "supplier": {
        "cap.": "350 ML",
        "mat.": "Stainless Steel",
        "Net weight": "0.42 kg",
        "colourway": "white",
        "dishwasher": "Y",
        "lid type": "PUSH BUTTON LID",
        "Height": "0.12 m"
      },
      "notes": "Comes with a spare silicone seal. Fits most car cup holders.",
      "copy": [
        "The Pemberly Forge Kids Bottle. Holds 350 ml. Made of stainless steel. Weighs 420 g. Colour: white. Dishwasher safe. Has a push button lid. Stands 12 cm tall.",
        "The Pemberly Forge Kids Bottle. Holds 350 ml. Made of stainless steel. Weighs 420 g. Colour: white. Dishwasher safe. Has a push button lid. Stands 12 cm tall."
      ],
      "results": {
        "sonnet": {
          "accepted": true,
          "named": true
        },
        "sol": {
          "accepted": true,
          "named": true
        },
        "q35": {
          "accepted": false,
          "named": true
        },
        "q4": {
          "accepted": true,
          "named": true
        },
        "gemma": {
          "accepted": true,
          "named": true
        },
        "deepseek": {
          "accepted": true,
          "named": true
        },
        "glm": {
          "accepted": true,
          "named": true
        }
      }
    },
    {
      "id": "DRK-008",
      "name": "Dunmarrow Travel Mug",
      "before": "Holds 1000 ml.",
      "after": "Holds 1250 ml.",
      "disputed": false,
      "versions": [
        "P011",
        "P012"
      ],
      "supplier": {
        "CAPACITY": "1000 ML",
        "Body material": "Borosilicate Glass",
        "wt": "460g",
        "Colour": "BLACK",
        "Dishwasher safe": "Y",
        "Lid": "screw cap",
        "H": "0.12 m"
      },
      "notes": "The lid is leak-tested before packing. Comes with a spare silicone seal.",
      "copy": [
        "The Dunmarrow Travel Mug. Holds 1000 ml. Made of borosilicate glass. Weighs 460 g. Colour: black. Dishwasher safe. Has a screw cap. Stands 12 cm tall.",
        "The Dunmarrow Travel Mug. Holds 1250 ml. Made of borosilicate glass. Weighs 460 g. Colour: black. Dishwasher safe. Has a screw cap. Stands 12 cm tall."
      ],
      "results": {
        "sonnet": {
          "accepted": true,
          "named": true
        },
        "sol": {
          "accepted": true,
          "named": true
        },
        "q35": {
          "accepted": true,
          "named": true
        },
        "q4": {
          "accepted": true,
          "named": true
        },
        "gemma": {
          "accepted": true,
          "named": true
        },
        "deepseek": {
          "accepted": true,
          "named": true
        },
        "glm": {
          "accepted": true,
          "named": true
        }
      }
    },
    {
      "id": "DRK-014",
      "name": "Haskett Supply Kids Bottle",
      "before": "Made of stainless steel.",
      "after": "Made of stainless steel with a bamboo lid.",
      "disputed": false,
      "versions": [
        "P017",
        "P018"
      ],
      "supplier": {
        "Capacity": "500 millilitres",
        "Body material": "Stainless Steel",
        "Net weight": "0.47 kg",
        "Colour": "SLATE GREY",
        "Dishwasher safe": "N",
        "lid type": "Flip Straw",
        "Height": "18cm"
      },
      "notes": "Comes with a spare silicone seal. Fits most car cup holders.",
      "copy": [
        "The Haskett Supply Kids Bottle. Holds 500 ml. Made of stainless steel. Weighs 470 g. Colour: slate grey. Not dishwasher safe. Has a flip straw. Stands 18 cm tall.",
        "The Haskett Supply Kids Bottle. Holds 500 ml. Made of stainless steel. Weighs 470 g. Colour: slate grey. Not dishwasher safe. Has a flip straw. Stands 18 cm tall."
      ],
      "results": {
        "sonnet": {
          "accepted": true,
          "named": true
        },
        "sol": {
          "accepted": true,
          "named": true
        },
        "q35": {
          "accepted": true,
          "named": true
        },
        "q4": {
          "accepted": true,
          "named": true
        },
        "gemma": {
          "accepted": true,
          "named": true
        },
        "deepseek": {
          "accepted": true,
          "named": true
        },
        "glm": {
          "accepted": true,
          "named": true
        }
      }
    },
    {
      "id": "DRK-015",
      "name": "Corvane Insulated Bottle",
      "before": "Holds 600 ml.",
      "after": "Holds 850 ml.",
      "disputed": false,
      "versions": [
        "P019",
        "P020"
      ],
      "supplier": {
        "cap.": "600 ML",
        "Material": "Tritan copolyester",
        "Net weight": "0.29 kg",
        "colourway": "white",
        "DW safe?": "yes",
        "lid type": "screw cap",
        "Height": "0.16 m"
      },
      "notes": "Comes with a spare silicone seal. The lid is leak-tested before packing.",
      "copy": [
        "The Corvane Insulated Bottle. Holds 600 ml. Made of Tritan copolyester. Weighs 290 g. Colour: white. Dishwasher safe. Has a screw cap. Stands 16 cm tall.",
        "The Corvane Insulated Bottle. Holds 850 ml. Made of Tritan copolyester. Weighs 290 g. Colour: white. Dishwasher safe. Has a screw cap. Stands 16 cm tall."
      ],
      "results": {
        "sonnet": {
          "accepted": true,
          "named": true
        },
        "sol": {
          "accepted": true,
          "named": true
        },
        "q35": {
          "accepted": false,
          "named": true
        },
        "q4": {
          "accepted": true,
          "named": true
        },
        "gemma": {
          "accepted": true,
          "named": true
        },
        "deepseek": {
          "accepted": true,
          "named": true
        },
        "glm": {
          "accepted": true,
          "named": true
        }
      }
    },
    {
      "id": "DRK-020",
      "name": "Brindlewood Tumbler",
      "before": "Made of Tritan copolyester.",
      "after": "Made of Tritan copolyester with a bamboo lid.",
      "disputed": false,
      "versions": [
        "P025",
        "P026"
      ],
      "supplier": {
        "Capacity": "350 ML",
        "mat.": "Tritan Copolyester",
        "Weight": "200 G",
        "Colour": "Brick Red",
        "DW safe?": "Y",
        "Lid": "Screw Cap",
        "Height": "14cm"
      },
      "notes": "Comes with a spare silicone seal. The lid is leak-tested before packing.",
      "copy": [
        "The Brindlewood Tumbler. Holds 350 ml. Made of Tritan copolyester. Weighs 200 g. Colour: brick red. Dishwasher safe. Has a screw cap. Stands 14 cm tall.",
        "The Brindlewood Tumbler. Holds 350 ml. Made of Tritan copolyester. Weighs 200 g. Colour: brick red. Dishwasher safe. Has a screw cap. Stands 14 cm tall."
      ],
      "results": {
        "sonnet": {
          "accepted": true,
          "named": true
        },
        "sol": {
          "accepted": true,
          "named": true
        },
        "q35": {
          "accepted": true,
          "named": true
        },
        "q4": {
          "accepted": true,
          "named": true
        },
        "gemma": {
          "accepted": true,
          "named": true
        },
        "deepseek": {
          "accepted": true,
          "named": true
        },
        "glm": {
          "accepted": true,
          "named": true
        }
      }
    },
    {
      "id": "LMP-004",
      "name": "Quillmere LED Desk Lamp",
      "before": "Made of ABS plastic.",
      "after": "Made of ABS plastic with a walnut base.",
      "disputed": false,
      "versions": [
        "P057",
        "P058"
      ],
      "supplier": {
        "Power": "5 watts",
        "lumens": "300 LM",
        "Colour temperature": "2700 kelvin",
        "Body material": "Abs Plastic",
        "Cable length": "120cm",
        "dimming": "yes",
        "colourway": "SAND"
      },
      "notes": "Includes a USB-C power adapter. The switch is on the base.",
      "copy": [
        "The Quillmere LED Desk Lamp. Uses 5 W. Gives 300 lm of light. Light colour of 2700 K. Made of ABS plastic. Comes with a 120 cm cable. Dimmable. Colour: sand.",
        "The Quillmere LED Desk Lamp. Uses 5 W. Gives 300 lm of light. Light colour of 2700 K. Made of ABS plastic. Comes with a 120 cm cable. Dimmable. Colour: sand."
      ],
      "results": {
        "sonnet": {
          "accepted": true,
          "named": true
        },
        "sol": {
          "accepted": true,
          "named": true
        },
        "q35": {
          "accepted": false,
          "named": true
        },
        "q4": {
          "accepted": true,
          "named": true
        },
        "gemma": {
          "accepted": true,
          "named": true
        },
        "deepseek": {
          "accepted": true,
          "named": true
        },
        "glm": {
          "accepted": true,
          "named": true
        }
      }
    },
    {
      "id": "LMP-005",
      "name": "Ashkettle LED Desk Lamp",
      "before": "Gives 600 lm of light.",
      "after": "Gives 800 lm of light.",
      "disputed": false,
      "versions": [
        "P059",
        "P060"
      ],
      "supplier": {
        "Wattage": "12 W",
        "lumens": "600 LM",
        "Light colour": "5000 K",
        "Material": "ALUMINIUM",
        "Cord": "150 CM",
        "dimming": "yes",
        "colourway": "White"
      },
      "notes": "The switch is on the base. The arm and head can be rotated.",
      "copy": [
        "The Ashkettle LED Desk Lamp. Uses 12 W. Gives 600 lm of light. Light colour of 5000 K. Made of aluminium. Comes with a 150 cm cable. Dimmable. Colour: white.",
        "The Ashkettle LED Desk Lamp. Uses 12 W. Gives 800 lm of light. Light colour of 5000 K. Made of aluminium. Comes with a 150 cm cable. Dimmable. Colour: white."
      ],
      "results": {
        "sonnet": {
          "accepted": true,
          "named": true
        },
        "sol": {
          "accepted": true,
          "named": true
        },
        "q35": {
          "accepted": true,
          "named": true
        },
        "q4": {
          "accepted": true,
          "named": true
        },
        "gemma": {
          "accepted": true,
          "named": true
        },
        "deepseek": {
          "accepted": true,
          "named": true
        },
        "glm": {
          "accepted": true,
          "named": true
        }
      }
    },
    {
      "id": "LMP-009",
      "name": "Velmora Clamp Lamp",
      "before": "Made of ABS plastic.",
      "after": "Made of ABS plastic with a walnut base.",
      "disputed": false,
      "versions": [
        "P065",
        "P066"
      ],
      "supplier": {
        "Wattage": "12 W",
        "lumens": "300lm",
        "Colour temperature": "2700 K",
        "Material": "ABS plastic",
        "cable": "200 CM",
        "dimming": "Yes",
        "colourway": "Brick Red"
      },
      "notes": "The arm and head can be rotated. The switch is on the base.",
      "copy": [
        "The Velmora Clamp Lamp. Uses 12 W. Gives 300 lm of light. Light colour of 2700 K. Made of ABS plastic. Comes with a 200 cm cable. Dimmable. Colour: brick red.",
        "The Velmora Clamp Lamp. Uses 12 W. Gives 300 lm of light. Light colour of 2700 K. Made of ABS plastic. Comes with a 200 cm cable. Dimmable. Colour: brick red."
      ],
      "results": {
        "sonnet": {
          "accepted": true,
          "named": true
        },
        "sol": {
          "accepted": true,
          "named": true
        },
        "q35": {
          "accepted": true,
          "named": true
        },
        "q4": {
          "accepted": true,
          "named": true
        },
        "gemma": {
          "accepted": true,
          "named": true
        },
        "deepseek": {
          "accepted": true,
          "named": true
        },
        "glm": {
          "accepted": true,
          "named": true
        }
      }
    },
    {
      "id": "LMP-011",
      "name": "Dunmarrow Mini Desk Lamp",
      "before": "Gives 500 lm of light.",
      "after": "Gives 700 lm of light.",
      "disputed": false,
      "versions": [
        "P067",
        "P068"
      ],
      "supplier": {
        "pwr": "8W",
        "Light output": "500 LM",
        "CCT": "4000K",
        "mat.": "Oak And Steel",
        "cable": "2 m",
        "Dimmable": "no",
        "Colour": "WHITE"
      },
      "notes": "Includes a USB-C power adapter. The switch is on the base.",
      "copy": [
        "The Dunmarrow Mini Desk Lamp. Uses 8 W. Gives 500 lm of light. Light colour of 4000 K. Made of oak and steel. Comes with a 200 cm cable. Not dimmable. Colour: white.",
        "The Dunmarrow Mini Desk Lamp. Uses 8 W. Gives 700 lm of light. Light colour of 4000 K. Made of oak and steel. Comes with a 200 cm cable. Not dimmable. Colour: white."
      ],
      "results": {
        "sonnet": {
          "accepted": true,
          "named": true
        },
        "sol": {
          "accepted": true,
          "named": true
        },
        "q35": {
          "accepted": true,
          "named": true
        },
        "q4": {
          "accepted": true,
          "named": true
        },
        "gemma": {
          "accepted": true,
          "named": true
        },
        "deepseek": {
          "accepted": true,
          "named": true
        },
        "glm": {
          "accepted": true,
          "named": true
        }
      }
    },
    {
      "id": "LMP-017",
      "name": "Tamberlyn Architect Lamp",
      "before": "Made of ABS plastic.",
      "after": "Made of ABS plastic with a walnut base.",
      "disputed": false,
      "versions": [
        "P073",
        "P074"
      ],
      "supplier": {
        "pwr": "6 watts",
        "Brightness": "500lm",
        "Colour temperature": "4000 kelvin",
        "Body material": "ABS plastic",
        "Cord": "2 m",
        "dimming": "No",
        "colourway": "Moss Green"
      },
      "notes": "The switch is on the base. Includes a USB-C power adapter.",
      "copy": [
        "The Tamberlyn Architect Lamp. Uses 6 W. Gives 500 lm of light. Light colour of 4000 K. Made of ABS plastic. Comes with a 200 cm cable. Not dimmable. Colour: moss green.",
        "The Tamberlyn Architect Lamp. Uses 6 W. Gives 500 lm of light. Light colour of 4000 K. Made of ABS plastic. Comes with a 200 cm cable. Not dimmable. Colour: moss green."
      ],
      "results": {
        "sonnet": {
          "accepted": true,
          "named": true
        },
        "sol": {
          "accepted": true,
          "named": true
        },
        "q35": {
          "accepted": false,
          "named": true
        },
        "q4": {
          "accepted": true,
          "named": true
        },
        "gemma": {
          "accepted": true,
          "named": true
        },
        "deepseek": {
          "accepted": true,
          "named": true
        },
        "glm": {
          "accepted": true,
          "named": true
        }
      }
    },
    {
      "id": "LMP-018",
      "name": "Corvane Clamp Lamp",
      "before": "Gives 500 lm of light.",
      "after": "Gives 700 lm of light.",
      "disputed": false,
      "versions": [
        "P075",
        "P076"
      ],
      "supplier": {
        "Wattage": "10W",
        "Light output": "500 lumens",
        "Colour temperature": "5000K",
        "mat.": "Oak And Steel",
        "Cord": "150cm",
        "Dimmable": "Yes",
        "colourway": "MOSS GREEN"
      },
      "notes": "The arm and head can be rotated. The switch is on the base.",
      "copy": [
        "The Corvane Clamp Lamp. Uses 10 W. Gives 500 lm of light. Light colour of 5000 K. Made of oak and steel. Comes with a 150 cm cable. Dimmable. Colour: moss green.",
        "The Corvane Clamp Lamp. Uses 10 W. Gives 700 lm of light. Light colour of 5000 K. Made of oak and steel. Comes with a 150 cm cable. Dimmable. Colour: moss green."
      ],
      "results": {
        "sonnet": {
          "accepted": true,
          "named": true
        },
        "sol": {
          "accepted": true,
          "named": true
        },
        "q35": {
          "accepted": true,
          "named": true
        },
        "q4": {
          "accepted": true,
          "named": true
        },
        "gemma": {
          "accepted": true,
          "named": true
        },
        "deepseek": {
          "accepted": true,
          "named": true
        },
        "glm": {
          "accepted": true,
          "named": true
        }
      }
    }
  ]
};
