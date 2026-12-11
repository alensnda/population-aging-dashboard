package com.aging.dto;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.util.List;

/**
 * 城乡老龄化对比（方案 B：全国 2010↔2020 对比 + 2010 分省明细）
 */
@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class UrbanRuralDTO {

    /** 全国口径（2010 五类 + 2020 城镇/乡村） */
    private List<UrbanRuralRowDTO> national;

    /** 2010 分省明细（31 省 × 城乡四类） */
    private List<UrbanRuralRowDTO> provinces;
}