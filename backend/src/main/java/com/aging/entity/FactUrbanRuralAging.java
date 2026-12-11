package com.aging.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.math.BigDecimal;

/**
 * 城乡老龄化对比（2010 分省+全国；2020 全国）
 */
@Data
@TableName("fact_urban_rural_aging")
public class FactUrbanRuralAging {

    /** 主键 */
    @TableId(type = IdType.AUTO)
    private Long id;

    /** 行政区划代码，0=全国 */
    private Long regionAdcode;

    /** 地区名 */
    private String regionName;

    /** 年份（2010 六普 / 2020 七普） */
    private Integer year;

    /** 城乡：城市/镇/乡村/城镇 */
    private String urbanRural;

    /** 总人口（人） */
    private Long totalPop;

    /** 60+ 人口（2020 全国官方未公开可解析，留空） */
    @TableField("pop_60_plus")
    private Long pop60Plus;

    /** 65+ 人口（同上） */
    @TableField("pop_65_plus")
    private Long pop65Plus;

    /** 60 岁及以上占比（%） */
    @TableField("pct_60_plus")
    private BigDecimal pct60Plus;

    /** 65 岁及以上占比（%） */
    @TableField("pct_65_plus")
    private BigDecimal pct65Plus;

    /** 来源标识 */
    private String dataSource;
}