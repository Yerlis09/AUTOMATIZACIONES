from sqlalchemy import DATE, Column, DateTime, String, Integer
from src.db.db_connect import Base


class GestorNokia(Base):
    """Modelo del gestor Nokia"""
    __tablename__ = 'gestor_nokia'
    __table_args__ = {'schema': 'inv_tx'}
    rowid = Column(Integer, primary_key=True, autoincrement=True)
    id_gestor_n = Column(String)
    site_id = Column(String)
    deployment_icon = Column(String)
    site_name = Column(String)
    administrative_state = Column(String)
    operational_state = Column(String)
    firmware = Column(String)
    manufacturer = Column(String)
    manufacture_date = Column(String)
    part_number = Column(String)
    serial_number_manufacturer = Column(String)
    manufacturing_assembly_no = Column(String)
    manufacturing_deviations = Column(String)
    switch_model = Column(String)
    hw_revision = Column(String)
    hardware_class = Column(String)
    background_diagnostics_state = Column(String)
    background_diagnostics_fault_reason = Column(String)
    manufacturing_variant = Column(String)
    clei_code = Column(String)
    clli_code = Column(String)
    location = Column(String)
    coordinates = Column(String)
    shelf_class = Column(String)
    equipped_type = Column(String)
    assigned_type = Column(String)
    template_name = Column(String)
    port_template = Column(String)
    dynamic_uplink = Column(String)
    uplink_distribution = Column(String)
    console_access = Column(String)
    shelf_id = Column(String)
    name = Column(String)
    extended_shelf_id = Column(String)
    shelf_type = Column(String)
    present_shelf_type = Column(String)
    base_mac_address = Column(String)
    number_of_mac_addresses = Column(String)
    total_slots = Column(String)
    operational_slots = Column(String)
    installed_ports = Column(String)
    total_power_supplies = Column(String)
    total_fan_trays = Column(String)
    total_fans = Column(String)
    over_temperature_state = Column(String)
    low_temperature_state = Column(String)
    shelf_description = Column(String)
    ains_enabled = Column(String)
    is_managed = Column(String)
    serial_number_shelf_details = Column(String)
    expected_pf_amps = Column(String)
    pf_a_expected = Column(String)
    pf_b_expected = Column(String)
    virtual_chassis_local_slot = Column(String)
    virtual_fabric_link_state = Column(String)
    chassis_role = Column(String)
    shelf_mac_address = Column(String)
    software_repository = Column(String)
    synchronous_ethernet = Column(String)
    ptp_transparent_clock_shelf_details = Column(String)
    client_down_delay_seconds = Column(String)
    administrative_mode = Column(String)
    force_mode = Column(String)
    operational_mode = Column(String)
    mixed_mode_state_on_chassis_enabled = Column(String)
    state = Column(String)
    standby_status = Column(String)
    mode = Column(String)
    sub_node_details = Column(String)
    memory_usage_high = Column(String)
    tr3_imms_allow_imm_family_type = Column(String)
    kt2_imms_allow_imm_family_type = Column(String)
    kt1_imms_allow_imm_family_type = Column(String)
    tr3_imms_operational_imm_family_type = Column(String)
    kt2_imms_operational_imm_family_type = Column(String)
    kt1_imms_operational_imm_family_type = Column(String)
    tr3_imms_default_imm_family_type = Column(String)
    kt2_imms_default_imm_family_type = Column(String)
    kt1_imms_default_imm_family_type = Column(String)
    fp2 = Column(String)
    fp3 = Column(String)
    fp4 = Column(String)
    fp5 = Column(String)
    local_forward = Column(String)
    ptp_transparent_clock_feature = Column(String)
    system_profile = Column(String)
    last_reboot_reason = Column(String)
    admin_reboot_user = Column(String)
    admin_reboot_router = Column(String)
    admin_reboot_address = Column(String)
    admin_reboot_time_utc = Column(String)
    current_olc_state = Column(String)
    lock_olc_state = Column(String)
    license_points_consumed = Column(String)
    licensed_product = Column(String)
    poe_power_supply_source = Column(String)
    poe_power_supply_status = Column(String)
    poe_external_power_supply_status = Column(String)
    poe_maximum_power_budget = Column(String)
    pse_maximum_power_budget = Column(String)
    pse_power_consumed = Column(String)
    pse_power_available_poe = Column(String)
    pse_power_provisioned = Column(String)
    pse_power_available_general = Column(String)
    pse_power_committed = Column(String)
    poe_provisioned_power = Column(String)
    poe_plus_provisioned_power = Column(String)
    poe_plus_plus_provisioned_power = Column(String)
    poe_hpoe_provisioned_power = Column(String)
    poe_committed_power = Column(String)
    poe_plus_committed_power = Column(String)
    poe_plus_plus_committed_power = Column(String)
    poe_hpoe_committed_power = Column(String)
    maximum_power_budgeted = Column(String)
    power_committed = Column(String)
    power_available = Column(String)
    power_in_use = Column(String)
    software_version = Column(String)
    boot_code_version = Column(String)
    last_boot_time = Column(String)
    failure_reason = Column(String)
    alarm_status = Column(String)
    aggregated_alarm_status = Column(String)
    create_date = Column(DateTime)

    def to_dict_transf(self):
        columns = [
            'id_gestor_n', 'site_id', 'deployment_icon', 'site_name',
            'administrative_state', 'operational_state', 'firmware', 'manufacturer',
            'manufacture_date', 'part_number', 'serial_number_manufacturer',
            'manufacturing_assembly_no', 'manufacturing_deviations', 'switch_model',
            'hw_revision', 'hardware_class', 'background_diagnostics_state',
            'background_diagnostics_fault_reason', 'manufacturing_variant', 'clei_code',
            'clli_code', 'location', 'coordinates', 'shelf_class', 'equipped_type',
            'assigned_type', 'template_name', 'port_template', 'dynamic_uplink',
            'uplink_distribution', 'console_access', 'shelf_id', 'name',
            'extended_shelf_id', 'shelf_type', 'present_shelf_type', 'base_mac_address',
            'number_of_mac_addresses', 'total_slots', 'operational_slots', 'installed_ports',
            'total_power_supplies', 'total_fan_trays', 'total_fans', 'over_temperature_state',
            'low_temperature_state', 'shelf_description', 'ains_enabled', 'is_managed',
            'serial_number_shelf_details', 'expected_pf_amps', 'pf_a_expected', 'pf_b_expected',
            'virtual_chassis_local_slot', 'virtual_fabric_link_state', 'chassis_role',
            'shelf_mac_address', 'software_repository', 'synchronous_ethernet',
            'ptp_transparent_clock_shelf_details', 'client_down_delay_seconds',
            'administrative_mode', 'force_mode', 'operational_mode',
            'mixed_mode_state_on_chassis_enabled', 'state', 'standby_status', 'mode',
            'sub_node_details', 'memory_usage_high', 'tr3_imms_allow_imm_family_type',
            'kt2_imms_allow_imm_family_type', 'kt1_imms_allow_imm_family_type',
            'tr3_imms_operational_imm_family_type', 'kt2_imms_operational_imm_family_type',
            'kt1_imms_operational_imm_family_type', 'tr3_imms_default_imm_family_type',
            'kt2_imms_default_imm_family_type', 'kt1_imms_default_imm_family_type', 'fp2',
            'fp3', 'fp4', 'fp5', 'local_forward', 'ptp_transparent_clock_feature',
            'system_profile', 'last_reboot_reason', 'admin_reboot_user', 'admin_reboot_router',
            'admin_reboot_address', 'admin_reboot_time_utc', 'current_olc_state', 'lock_olc_state',
            'license_points_consumed', 'licensed_product', 'poe_power_supply_source',
            'poe_power_supply_status', 'poe_external_power_supply_status',
            'poe_maximum_power_budget', 'pse_maximum_power_budget', 'pse_power_consumed',
            'pse_power_available_poe', 'pse_power_provisioned', 'pse_power_available_general',
            'pse_power_committed', 'poe_provisioned_power', 'poe_plus_provisioned_power',
            'poe_plus_plus_provisioned_power', 'poe_hpoe_provisioned_power', 'poe_committed_power',
            'poe_plus_committed_power', 'poe_plus_plus_committed_power', 'poe_hpoe_committed_power',
            'maximum_power_budgeted', 'power_committed', 'power_available', 'power_in_use',
            'software_version', 'boot_code_version', 'last_boot_time', 'failure_reason',
            'alarm_status', 'aggregated_alarm_status', 'create_date'
        ]
        return {column: getattr(self, column) for column in columns}

    def to_dict(self):
        columns = ['site_id', 'site_name',
                   'location', 'coordinates', 'shelf_class']
        return {column: getattr(self, column) for column in columns}
