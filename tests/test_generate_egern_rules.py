import sys
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from generate_egern_rules import classify, classify_all, render_rule_set, build_rule_sets

def approved(record):
 record["public_export_allowed"]=True
 record["license_status"]="approved"
 return record

class EgernRuleSetTests(unittest.TestCase):
 def test_exact_and_suffix_domains_remain_distinct(self):
  exact=approved({"dataset_kind":"geosite","matcher_type":"domain","matcher_value":"example.com"})
  suffix=approved({"dataset_kind":"geosite","matcher_type":"domain_suffix","matcher_value":"example.com"})
  self.assertEqual(classify(exact)[0],"domain_set")
  self.assertEqual(classify(suffix)[0],"domain_suffix_set")

 def test_registered_country_is_never_geoip_set(self):
  record=approved({"dataset_kind":"ip-prefix","semantics":"rir-delegated-country","prefix":"192.0.2.0/24","address_family":4,"country_code":"US"})
  field,value,namespace=classify(record)
  self.assertEqual(field,"ip_cidr_set")
  self.assertEqual(namespace,"rir-country/US")
  self.assertNotEqual(field,"geoip_set")

 def test_network_registration_country_has_separate_namespace(self):
  record=approved({"dataset_kind":"ip-prefix","semantics":"network-registration-country","prefix":"2001:db8::/32","address_family":6,"country_code":"AD"})
  self.assertEqual(classify(record),("ip_cidr6_set","2001:db8::/32","network-registration-country/AD"))

 def test_true_geolocation_country_maps_to_geoip_set(self):
  record=approved({"dataset_kind":"geoip-country","semantics":"ip-geolocation-country","country_code":"us"})
  self.assertEqual(classify(record),("geoip_set","US","geoip"))

 def test_asn_metadata_maps_to_asn_set(self):
  record=approved({"dataset_kind":"asn-metadata","asn":13335})
  self.assertEqual(classify(record),("asn_set","AS13335","asn"))

 def test_rejects_unapproved_record(self):
  with self.assertRaisesRegex(ValueError,"not approved"):
   classify({"dataset_kind":"geosite","matcher_type":"domain","matcher_value":"example.com","public_export_allowed":False,"license_status":"review"})

 def test_renderer_is_deterministic_and_deduplicates(self):
  self.assertEqual(render_rule_set("domain_set",["z.example","a.example","a.example"]),'domain_set:\n  - "a.example"\n  - "z.example"\n')

 def test_build_rule_sets_namespaces_semantically(self):
  records=[
   approved({"dataset_kind":"ip-prefix","semantics":"rir-delegated-country","prefix":"192.0.2.0/24","address_family":4,"country_code":"US"}),
   approved({"dataset_kind":"ip-prefix","semantics":"network-registration-country","prefix":"198.51.100.0/24","address_family":4,"country_code":"US"})
  ]
  outputs=build_rule_sets(records)
  self.assertIn("rir-country/US.ip_cidr_set.yaml",outputs) if False else self.assertIn("rir-country/US.ip_cidr_set.yaml",outputs)
  self.assertIn("network-registration-country/US.ip_cidr_set.yaml",outputs)

 def test_country_metadata_does_not_emit_empty_or_misleading_rule(self):
  record=approved({"dataset_kind":"country-metadata","semantics":"rir-delegated-country-metadata","country_code":"US"})
  self.assertIsNone(classify(record))
  self.assertEqual(build_rule_sets([record]),{})


 def test_geosite_labels_are_not_flattened(self):
  a=approved({"dataset_kind":"geosite","target_label":"google","matcher_type":"domain_suffix","matcher_value":"a.com"})
  b=approved({"dataset_kind":"geosite","target_label":"github","matcher_type":"domain_suffix","matcher_value":"a.com"})
  outputs=build_rule_sets([a,b])
  self.assertIn("geosite/google.domain_suffix_set.yaml",outputs)
  self.assertIn("geosite/github.domain_suffix_set.yaml",outputs)

 def test_attribute_variant_is_subset_of_base_label(self):
  plain=approved({"dataset_kind":"geosite","target_label":"category-ai-!cn","matcher_type":"domain_suffix","matcher_value":"plain.com","rule_attributes":[]})
  tagged=approved({"dataset_kind":"geosite","target_label":"category-ai-!cn","matcher_type":"domain_suffix","matcher_value":"tagged.com","rule_attributes":["cn"]})
  outputs=build_rule_sets([plain,tagged])
  base=outputs["geosite/category-ai-!cn.domain_suffix_set.yaml"]
  variant=outputs["geosite/category-ai-!cn@cn.domain_suffix_set.yaml"]
  self.assertIn("plain.com",base); self.assertIn("tagged.com",base)
  self.assertIn("tagged.com",variant); self.assertNotIn("plain.com",variant)

 def test_asn_metadata_semantics_are_separated(self):
  reg=approved({"dataset_kind":"asn-metadata","semantics":"asn-registration-metadata","asn":13335})
  org=approved({"dataset_kind":"asn-metadata","semantics":"asn-origin-metadata","asn":13335})
  self.assertEqual(classify(reg)[2],"asn-registration")
  self.assertEqual(classify(org)[2],"asn-origin-metadata")

 def test_invalid_cidr_and_country_fail_closed(self):
  bad=approved({"dataset_kind":"ip-prefix","semantics":"rir-delegated-country","prefix":"192.0.2.1/24","address_family":4,"country_code":"US"})
  with self.assertRaisesRegex(ValueError,"canonical CIDR"): classify(bad)
  bad2=approved({"dataset_kind":"ip-prefix","semantics":"rir-delegated-country","prefix":"192.0.2.0/24","address_family":4,"country_code":"USA"})
  with self.assertRaisesRegex(ValueError,"alpha-2"): classify(bad2)
  bad3=approved({"dataset_kind":"ip-prefix","semantics":"rir-delegated-country","prefix":"192.0.2.0/24","address_family":6,"country_code":"US"})
  with self.assertRaisesRegex(ValueError,"does not match"): classify(bad3)

 def test_unsupported_geosite_semantics_fail_closed(self):
  rec=approved({"dataset_kind":"geosite","target_label":"x","matcher_type":"domain","matcher_value":"a.com","invert":True})
  with self.assertRaisesRegex(ValueError,"not supported"): classify(rec)

if __name__=="__main__": unittest.main()
